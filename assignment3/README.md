# Assignment 3 – Project I'm proud of

**Link:** https://github.com/Sneh9110/AI-Media-Forensics-System

AI Media Forensics System - detects whether an image is real or AI-generated.

## Why it's hard

1. AI-generated images look completely real to the eye, so I couldn't rely on what's visible - I had to look for hidden traces in the frequency domain (FFT/DCT) and combine that with a CNN, and every new image generator leaves slightly different traces.
2. For something used as evidence, a confident wrong answer is worse than "not sure", so I calibrated the confidence scores (temperature scaling) and added Grad-CAM heatmaps that show which part of the image looked suspicious.
3. It has to keep learning from new fakes without forgetting the old ones, so I used a replay buffer and Elastic Weight Consolidation (EWC) to stop the model from overwriting what it already learned.
