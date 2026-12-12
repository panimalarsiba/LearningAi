# Module 01 Bitrate & Sub-Stream Memo
- 720p probe: codec_name=h264 width=1280 height=720 avg_frame_rate=25/1 bit_rate=95627 
- 360p probe: codec_name=h264 width=640 height=360 avg_frame_rate=25/1 bit_rate=46564 
- Formula: bitrate (bps) / 8 / 1024 / 1024 * 86400 / 1024 = GiB/day per stream.
- Decode & detection impact: 360p has 1/4 the pixels of 720p, lowering decode and detector cost.
- Recommendation: Point detection at a low-resolution sub-stream and keep high resolution for recording.
