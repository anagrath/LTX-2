"""Frozen-audio landscape generation with retained distilled LTX-2.5 blocks.

Local composition of official audio encoding, frozen-audio denoising and source
waveform passthrough; the guided upstream A2Vid CLI is a different pipeline.
"""
from contextlib import ExitStack
from dataclasses import replace
import hashlib
import json
import logging
import time
import torch
from ltx_core.model.audio_vae import encode_audio as vae_encode_audio
from ltx_core.model.video_vae import AUTO_TILING, get_video_chunks_number
from ltx_core.types import Audio, VideoPixelShape
from ltx_pipelines.chunks import (ChunkConfig, generate_uniform_chunks, denoise_chunks,
    spatially_upsample_chunks, decode_chunks, split_decoded_chunks, replace_chunks_audio)
from ltx_pipelines.chunks.layout import uniform_chunk_layouts
from ltx_pipelines.distilled import ANCESTRAL_NOISE_SEED_OFFSET, ANCESTRAL_STAGE_2_NOISE_SEED_OFFSET
from ltx_pipelines.utils.blocks import AudioConditioner
from ltx_pipelines.utils.constants import DISTILLED_SIGMAS, STAGE_2_DISTILLED_SIGMAS
from ltx_pipelines.utils.media_io import decode_audio_from_file, encode_video
from ltx_pipelines.utils.types import ImageConditioningInput
from ripper3_je_native import glm_state, prepare_story_run


def validate_job(args):
    """Reject unsupported geometry, missing audio and overwriting prior output."""
    if args.num_frames < 1 or (args.num_frames-1) % 8:
        raise ValueError("num_frames must be 8*k+1")
    if args.width < 64 or args.height < 64 or args.width % 64 or args.height % 64:
        raise ValueError("Dimensions must be positive multiples of 64")
    if not args.audio.is_file():
        raise ValueError("audio must name an existing local file")
    if any((args.output_dir/name).exists() for name in ("video.mp4", "result.json")):
        raise ValueError("Choose a fresh output directory")


@torch.inference_mode()
def run_audio_job(args, pipeline):
    """Generate video while freezing the supplied audio in both denoising stages."""
    validate_job(args)
    state = glm_state()
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    prompts = json.loads(args.story_plan.read_text())["prompts"]
    start = time.monotonic()
    report = {"status": "running", "model": "LTX-2.5 distilled",
              "audio_conditioned": True, "audio_regenerated": False,
              "audio": str(args.audio), "audio_sha256": hashlib.sha256(args.audio.read_bytes()).hexdigest(),
              "image": str(args.image), "width": args.width, "height": args.height,
              "frames": args.num_frames, "fps": 24, "seed": args.seed, "glm_state": state}
    torch.cuda.reset_peak_memory_stats()
    try:
        config = ChunkConfig(chunk_pixel_frames=args.chunk_frames,
                             next_video_carry_frames=args.carry_frames)
        ctx, contexts = prepare_story_run(pipeline, prompts, seed=args.seed,
            height=args.height, width=args.width, frame_rate=24, num_frames=args.num_frames,
            images=[ImageConditioningInput.at(str(args.image), 0, 1.0)], color_space=None,
            enhance_prompt=False, enhance_static_cache=False, vae_dtype=None,
            tiling_config=AUTO_TILING, generated_keyframes=0, decode_with_keyframes=False,
            chunk_config=config)
        decoded_audio = decode_audio_from_file(str(args.audio), pipeline.device, 0, None)
        if decoded_audio is None:
            raise ValueError("Could not decode source audio")
        conditioner = AudioConditioner(
            "/home/anagrath/ai/models/LTX-2.5/vae/ltx-2.5-audio-vae-bf16.safetensors",
            pipeline.dtype, pipeline.device)
        encoded_audio = conditioner(lambda encoder: vae_encode_audio(decoded_audio, encoder, None))
        source_audio = Audio(waveform=decoded_audio.waveform.squeeze(0).cpu(),
                             sampling_rate=decoded_audio.sampling_rate)
        del decoded_audio
        target = VideoPixelShape(batch=1, frames=ctx.num_frames, height=ctx.stage_1_height,
                                 width=ctx.stage_1_width, fps=24)
        if len(uniform_chunk_layouts(target_pixel_shape=target, config=config)) != len(contexts):
            raise ValueError("Window count does not match prompt count")
        raw = generate_uniform_chunks(target=target, context=contexts[0], device=pipeline.device,
            dtype=ctx.dtype, config=config, video_scale_factors=pipeline.stage.video_scale_factors,
            audio_latent=encoded_audio,
            make_video_conditionings=pipeline._video_conditionings(ctx.images, ctx.num_frames))

        def scripted():
            for index, chunk in enumerate(raw):
                logging.info("Audio-driven window %d/%d", index+1, len(prompts))
                yield replace(chunk, video_context=contexts[index].video,
                              audio_context=contexts[index].audio)

        base = denoise_chunks(scripted(), pipeline.stage,
            sigmas=DISTILLED_SIGMAS.to(pipeline.device), noiser=ctx.noiser,
            fps=24, noise_scale=1.0, freeze_audio=True,
            **pipeline._sampler_kwargs(args.seed, ANCESTRAL_NOISE_SEED_OFFSET))
        refined = denoise_chunks(spatially_upsample_chunks(base, pipeline.upsampler), pipeline.stage,
            sigmas=STAGE_2_DISTILLED_SIGMAS.to(pipeline.device), noiser=ctx.noiser,
            fps=24, freeze_audio=True,
            **pipeline._sampler_kwargs(args.seed, ANCESTRAL_STAGE_2_NOISE_SEED_OFFSET))
        decoded = decode_chunks(refined, pipeline.video_decoder, audio_decoder=None, fps=24,
            tiling_config=ctx.tiling_config, generator=ctx.generator, dtype=ctx.vae_dtype)
        streamed = replace_chunks_audio(decoded, source_audio, 24)
        with ExitStack() as lifetime:
            lifetime.enter_context(pipeline.stage.resident())
            for component in (pipeline.video_decoder, pipeline.upsampler):
                lifetime.enter_context(component.resident())
            video, audio, sample_rate = split_decoded_chunks(streamed)
            try:
                encode_video(video=video, fps=24, audio=audio, output_path=str(output/"video.mp4"),
                    audio_sampling_rate=sample_rate,
                    video_chunks_number=get_video_chunks_number(ctx.num_frames, ctx.tiling_config))
            finally:
                for iterator in (video, audio, streamed, decoded):
                    close = getattr(iterator, "close", None)
                    if close is not None:
                        close()
        torch.cuda.synchronize()
        report["status"] = "completed"
    except BaseException as error:
        report.update(status="failed", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        report.update(wall_s=time.monotonic()-start,
                      peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                      peak_reserved_bytes=torch.cuda.max_memory_reserved())
        (output/"result.json").write_text(json.dumps(report, indent=2)+"\n")
    return report
