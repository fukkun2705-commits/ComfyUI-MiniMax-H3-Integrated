# Clip Join Audio Align

This component is installed together with ComfyUI-MiniMax-H3-Integrated. See the [root README](../README.md); do not install it separately.

The audio-alignment helpers compare the joined image frame count and audio duration at 24 fps, applying a small waveform adjustment when needed. The safety limit is 1.5 frames per join. Larger unexpected discrepancies raise an error instead of being hidden.
