"""Run a single title's queued video shots inside Ripper's managed lease."""
import argparse
import json
import logging
from pathlib import Path
import sys

from ripper_rtx.guard import require_lease
from ripper3_audio_video import run_audio_job
from ripper3_je_native import build_pipeline
from ripper3_ltx_worker import PromptCache, job_args
from ltx_pipelines.utils.types import OffloadMode

def main():
    logging.basicConfig(level=logging.INFO)
    require_lease()
    manifest=Path(sys.argv[1])
    pipeline=build_pipeline(decoder_mode='chunked_eager',offload_mode=OffloadMode.DISK)
    pipeline.prompt_encoder=PromptCache(pipeline.prompt_encoder,pipeline.device,max_bytes=192*1024**2)
    config=argparse.Namespace(compile=False,decoder_mode='chunked_eager',scene_cache_dir=None)
    for name in json.loads(manifest.read_text()):
        job=Path(name)
        print(f'BEGIN {job.parent.name}',flush=True)
        require_lease()
        options=job_args(json.loads(job.read_text()),config)
        run_audio_job(options,pipeline)
        print(f'DONE {job.parent.name}',flush=True)

if __name__=='__main__':
    main()
