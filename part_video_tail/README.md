# Part Video Tail

This component is installed together with ComfyUI-MiniMax-H3-Integrated. See the [root README](../README.md); do not install it separately.

H3PartVideoTail accepts a path to the previous Part’s MP4 (absolute or relative to ComfyUI’s output directory) and returns the last N decoded frames. In the V2 workflow, tail_frames is 22. The native AV latent is stored and loaded separately by the Motion Context nodes.

Part1 NEW skips the previous MP4 read, so video_path may be empty. For Part2+ CONTINUE, manually enter the immediately preceding Part’s saved MP4 path. This helper does not automatically update the widget.
