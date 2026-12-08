"""Retain the already validated ROCm or Metal LTX runtime for queued production shots."""
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import replace
from unittest.mock import patch
import fcntl
import inspect
import json
import logging
import os
import resource
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import torch

def local_guard(host):
    processes = subprocess.check_output(['ps','-axo','pid=,comm=,args='],text=True)
    conflicting = ('gpu_worker.py','rpc-server','run-ace','/production/render','/ltx-mac/compiled_fixture.py','/ltx-halo/benchmark.py')
    for line in processes.splitlines():
        row=line.strip().split(maxsplit=2)
        if len(row)<3 or int(row[0]) == os.getpid() or row[1] in ('bash','sh','ps','awk'):
            continue
        if any(term in row[2] for term in conflicting):
            raise RuntimeError(f'{host} already has a competing GPU process ({row[0]})')

@contextmanager
def halo_attention(force_math):
    from ltx_core.model.transformer.attention import PytorchAttention
    from ltx_core.model.video_vae.transformer.config import DiffVAEMode
    from torch.nn.attention import SDPBackend, sdpa_kernel
    from torch.nn.functional import scaled_dot_product_attention
    resolve=DiffVAEMode.resolve
    original=PytorchAttention.__call__

    def attention(self,q,k,v,heads,mask=None):
        if not force_math:
            if q.shape==k.shape==v.shape and q.shape[1]>4096 and heads==32 and mask is None:
                return torch.cat([original(self,query,k,v,heads,None)
                                  for query in q.split(1536,dim=1)],dim=1)
            return original(self,q,k,v,heads,mask)
        batch, _, hidden=q.shape
        head=hidden//heads
        q,k,v=(x.reshape(batch,-1,heads,head).transpose(1,2) for x in (q,k,v))
        if mask is not None:
            if mask.ndim==2: mask=mask.unsqueeze(0)
            if mask.ndim==3: mask=mask.unsqueeze(1)
        output=[]
        block=256 if k.shape[-2]>2048 else q.shape[-2]
        with sdpa_kernel(SDPBackend.MATH):
            for start in range(0,q.shape[-2],block):
                row_mask=mask
                if mask is not None and mask.shape[-2]==q.shape[-2]:
                    row_mask=mask[...,start:start+block,:]
                part=scaled_dot_product_attention(q[...,start:start+block,:],k,v,attn_mask=row_mask,
                                                  dropout_p=0.,is_causal=False)
                output.append(part)
        return torch.cat(output,dim=-2).transpose(1,2).reshape(batch,-1,hidden)

    def decoder(mode):
        config=resolve(mode)
        return replace(config,compile_blocks=True) if mode is DiffVAEMode.CHUNKED_EAGER else config

    with patch.object(PytorchAttention,'__call__',attention), patch.object(DiffVAEMode,'resolve',decoder):
        yield

def verify_pixels(path, frames):
    import numpy as np
    # Reject corrupt single-color or frozen video before it reaches assembly.
    selected='+'.join(f'eq(n\\,{i})' for i in (0,frames//2,frames-1))
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(path),
        '-an','-vf',f'select={selected},scale=160:90','-pix_fmt','rgb24','-f','rawvideo','-'])
    pixels=np.frombuffer(raw,np.uint8).reshape(-1,90,160,3)
    if len(pixels)<3 or min(np.std(p,axis=(0,1)).mean() for p in pixels) < 3:
        raise RuntimeError('Rendered video has a solid or invalid sample frame')

def main():
    host, lease = sys.argv[1:]
    soft, hard=resource.getrlimit(resource.RLIMIT_NOFILE)
    budget=16384 if hard==resource.RLIM_INFINITY else min(hard,16384)
    if soft<budget: resource.setrlimit(resource.RLIMIT_NOFILE,(budget,hard))
    home=Path.home()
    root=home/f'ai/outputs/video-pipeline-expansion-20261203/ltx-{host}'
    container=Path(__file__).resolve().parent
    if not lease.startswith('qa-') or host not in ('halo','mac'):
        raise ValueError('Require the owner-authorized distributed pause')
    lock_path=(root.parent/'backend-smoke/audio-tuning.lock' if host=='halo' else root/'production-render.lock')
    with lock_path.open('a') as lock, ExitStack() as stack:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        local_guard(host)
        logging.basicConfig(level=logging.INFO,stream=sys.stderr)
        sys.path.insert(0,str(root/('source' if host=='halo' else 'src')))
        sys.path.insert(0,str(root))
        sys.path.insert(0,str(container))
        from ltx_core.model.video_vae.transformer import DiffVAEMode
        from ltx_pipelines.distilled import DistilledPipeline
        from ltx_pipelines.utils.model_paths import ModelPaths
        from ltx_pipelines.utils.types import OffloadMode
        from ripper3_ltx_worker import PromptCache
        if host=='halo':
            if torch.version.hip is None or not torch.cuda.is_available():
                raise RuntimeError('Native Halo ROCm device is unavailable')
            import run_hip
            _, weights=run_hip.models(root)
            device=torch.device('cuda:0')
            offload=OffloadMode.DISK
            from ltx_pipelines.utils.blocks import DiffusionStage
            adapter=lambda output: run_hip.adapt_wrapper(root,output,{})
            from grouped_neighborhood import launch_grouped
            from neighborhood_launch import configure_neighborhood
            def halo_launch(_original,q,k,v,_kernel_size,scale):
                return launch_grouped(q,k,v,scale,16,1,1,1,1)
            decode=lambda _: configure_neighborhood(halo_launch)
            attention_fallback=container/'halo-force-math'
            force_math=attention_fallback.exists()
            logging.info('Halo attention backend %s','tiled math' if force_math else 'tiled native')
            stack.enter_context(halo_attention(force_math))
        else:
            if not torch.backends.mps.is_available() or torch.__version__!='2.14.1':
                raise RuntimeError('Require verified native Metal overlay')
            import run_mps
            from metal_diffvae import decoder_variant
            from compiled_fixture import metal_compilation, native_attention
            from ltx_pipelines.utils.blocks import DiffusionStage
            manifest=json.loads((root/'fixture/model-manifest.json').read_text())
            weights={Path(x['path']).name:run_mps.checkpoint(root,manifest,x['path'],
                     shared='text_encoders/' in x['path']) for x in manifest['files']
                     if x['path'].split('/',1)[0] in {'diffusion_models','text_encoders','vae','latent_upscale_models'}}
            device=torch.device('mps')
            offload=OffloadMode.DISK
            adapter=run_mps.adapt_frozen_wrapper
            decode=lambda record: decoder_variant('mpsgraph_attention',record)
            stack.enter_context(native_attention())
        tr=weights['ltx-2.5-22b-distilled-transformer-bf16.safetensors']
        vae=weights['ltx-2.5-audio-vae-bf16.safetensors']
        paths=ModelPaths.from_split(transformer_path=tr,
            text_encoder_path=weights['gemma4-12b-with-proj-ltx-2.5-bf16.safetensors'],
            video_vae_path=weights['ltx-2.5-video-vae-bf16.safetensors'],audio_vae_path=vae)
        pipeline=DistilledPipeline(model_paths=paths,device=device,loras=[],quantization=None,
            offload_mode=offload,
            diffvae_optimization=DiffVAEMode.CHUNKED_EAGER,
            spatial_upsampler_path=weights['ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors'])
        if host=='mac':
            pipeline.stage=DiffusionStage.from_checkpoint(tr,pipeline.dtype,device,offload_mode=OffloadMode.NONE,
                compilation_config=metal_compilation())
        else:
            pipeline.stage=DiffusionStage.from_checkpoint(tr,pipeline.dtype,device,offload_mode=OffloadMode.NONE)
        for component in (pipeline.stage,pipeline.video_decoder,pipeline.upsampler):
            stack.enter_context(component.resident())
        if host=='halo':
            from ltx_pipelines.utils.blocks import PromptEncoder
            torch.set_num_threads(12)
            cpu_prompt=PromptEncoder(paths,torch.float32,torch.device('cpu'),offload_mode=OffloadMode.NONE)
            def encode_on_cpu(*args,**kwargs):
                outputs=cpu_prompt(*args,**kwargs)
                result=[]
                for output in outputs:
                    fields={}
                    for key,tensor in output._asdict().items():
                        if isinstance(tensor,torch.Tensor):
                            if tensor.is_floating_point():
                                if not torch.isfinite(tensor).all():
                                    raise RuntimeError(f'Invalid CPU prompt component {key}')
                                tensor=tensor.to(device=device,dtype=pipeline.dtype)
                            else:
                                tensor=tensor.to(device=device)
                        fields[key]=tensor
                    result.append(output._replace(**fields))
                return result
            pipeline.prompt_encoder=encode_on_cpu
        pipeline.prompt_encoder=PromptCache(pipeline.prompt_encoder,device)
        print(json.dumps({'status':'ready','backend':host,'torch':torch.__version__}),flush=True)
        for line in sys.stdin:
            folder=Path(json.loads(line)['folder']).resolve(strict=True)
            if container not in folder.parents:
                raise ValueError('Job must be staged in the production directory')
            source=json.loads((folder/'job.json').read_text())
            output=folder/'render'
            new=folder/'guide.png'
            source.update(output_dir=output,image=new,story_plan=folder/'story.json',
                audio=folder/'audio.wav',audio_vae=vae,reservation=lease,
                identity_references=[{'image':str(new),'strength':.75}])
            output.mkdir(exist_ok=False)
            runner=adapter(output)
            record={}
            if host=='halo':
                from ltx_core.tiling import DimensionSizeConfig, TileSizeConfig
                scope=inspect.unwrap(runner).__globals__
                scope['AUTO_TILING']=TileSizeConfig(frames=DimensionSizeConfig(64,40),
                    width=DimensionSizeConfig(768,160))
                mark_first=scope['mark_first']
                def check_limits(chunks,label):
                    for chunk in mark_first(chunks,label):
                        if label.startswith('denoise'):
                            video=chunk.video
                            finite=bool(torch.isfinite(video).all().item())
                            energy=float(video.float().std().item())
                            logging.info('%s finite %s std %.5f',label,finite,energy)
                            if not finite or energy<.0001:
                                attention_fallback.touch()
                                raise RuntimeError(f'{label}: invalid Halo latent')
                        yield chunk
                scope['mark_first']=check_limits
                base_generate=scope['generate_uniform_chunks']
                def verify_inputs(*args,**kwargs):
                    for chunk in base_generate(*args,**kwargs):
                        for name in ('video','audio'):
                            tensor=getattr(chunk,name,None)
                            if isinstance(tensor,torch.Tensor):
                                finite=bool(torch.isfinite(tensor).all().item())
                                logging.info('Before denoising %s finite %s',name,finite)
                                if not finite: raise RuntimeError(f'Invalid initial Halo {name}')
                        yield chunk
                scope['generate_uniform_chunks']=verify_inputs
                original_prepare=scope['prepare_story_run']
                def verify_context(*args,**kwargs):
                    context, prompts=original_prepare(*args,**kwargs)
                    for prompt in prompts:
                        for modality in ('video','audio'):
                            tensor=getattr(prompt,modality)
                            if tensor is not None:
                                finite=bool(torch.isfinite(tensor).all().item())
                                logging.info('Prompt %s finite %s',modality,finite)
                                if not finite: raise RuntimeError(f'Invalid Halo {modality} prompt')
                    return context,prompts
                scope['prepare_story_run']=verify_context

            try:
                with torch.inference_mode(), decode(record):
                    runner(SimpleNamespace(**source),pipeline)
                verify_pixels(output/'video.mp4',source['num_frames'])
                print(json.dumps({'status':'completed','id':folder.name}),flush=True)
            except Exception as err:
                print(json.dumps({'status':'failed','id':folder.name,'error':str(err)}),flush=True)
                raise

if __name__=='__main__':
    main()
