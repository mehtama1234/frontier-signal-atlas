# Primary Source Pin: DriveMoT (`arXiv:2612.12541`)

- **Title**: *DriveMoT: A Mixture of Transformers with Plug-in Visual Experts for Driving World Action Modeling*
- **Identifier**: `arXiv:2612.12541` (December 2026)
- **Paper URL**: https://papers.cool/arxiv/2612.12541
- **Project Page**: https://jiamingliu-jeremy.github.io/DriveMoT/
- **Inspection Scope**: `selected_sections_read` (verified Mixture-of-Transformers architecture, train-only plug-in visual expert supervision, zero-latency inference omission, and published NAVSIM `navhard` EPDMS and unlabeled video scaling results)

## 1. Core Mechanisms

1. **Mixture-of-Transformers (MoT) Driving World-Action Backbone**: Jointly denoises future video latents and ego trajectories within a unified driving World Action Model (WAM).
2. **Plug-in Visual Expert with Frozen Teacher**: Explicitly supervises future planning representations during training using a frozen visual teacher (DINOv3 features or metric depth).
3. **Zero Added Inference Latency**: Because the MoT backbone never reads the plug-in visual expert, the visual expert is used only during training and omitted at inference, adding zero planning latency.

## 2. Published Evaluation & Scaling Results

- **NAVSIM `navhard` (DriveMoT-DINO)**: Reaches `41.0` EPDMS (`+7.6%` above the strongest compared driving WAM).
- **Unlabeled Video Scaling**: Scaling to `1,000` additional hours of driving videos without human annotations or trajectory supervision raises `navhard` EPDMS by `+7.1%` to `43.9`.
- **Additional Evaluations**: Evaluates zero-shot planning on `nuScenes`, closed-loop `HUGSIM` driving, and robustness under visual corruptions.
