"""CPU checks for fixed source audio and landscape job validation."""
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
import torch
from ltx_core.types import Audio
from ltx_pipelines.chunks import replace_chunks_audio
from ripper3_audio_video import validate_job


@dataclass
class DecodedFixture:
    video: torch.Tensor
    audio: Audio | None = None


class AudioVideoTests(unittest.TestCase):
    def test_source_waveform_is_contiguous_across_chunks_and_not_regenerated(self):
        waveform=torch.arange(34,dtype=torch.float32).reshape(2,17)
        source=Audio(waveform=waveform,sampling_rate=48)
        chunks=[DecodedFixture(torch.zeros((4,1,1,3))),DecodedFixture(torch.zeros((5,1,1,3)))]
        out=list(replace_chunks_audio(iter(chunks),source,24))
        restored=torch.cat([chunk.audio.waveform for chunk in out],dim=-1)
        self.assertTrue(torch.equal(restored,waveform))
        self.assertEqual([chunk.audio.waveform.shape[-1] for chunk in out],[8,9])
        self.assertIs(out[0].video,chunks[0].video)

    def test_landscape_dimensions_and_existing_output_are_validated(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);audio=root/'song.wav';audio.touch()
            args=SimpleNamespace(num_frames=2041,width=1024,height=576,audio=audio,output_dir=root/'new')
            validate_job(args)
            args.width=1000
            with self.assertRaises(ValueError):validate_job(args)
            args.width=1024;args.output_dir.mkdir();(args.output_dir/'video.mp4').touch()
            with self.assertRaisesRegex(ValueError,'fresh'):validate_job(args)


if __name__=='__main__':unittest.main()
