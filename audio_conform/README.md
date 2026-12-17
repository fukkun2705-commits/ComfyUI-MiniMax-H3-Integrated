# Part Audio Frame Conform

This component is installed together with ComfyUI-MiniMax-H3-Integrated. See the [root README](../README.md); do not install it separately.

H3PartAudioFrameConform aligns the decoded audio to the full selected video timeline before the native Part trim. The workflow defaults limit corrections to 1% and 80 ms. Larger differences raise an error rather than silently hiding them. Small time conformation is not a guarantee that every Part boundary will be seamless.
