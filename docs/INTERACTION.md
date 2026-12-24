# AV3 • Agreement under partial observation

## Preregistered development protocol

[AV2](AGREEMENT.md) exposed these public development labels. Its full image control was perfect, so agreement accuracy merely repeated speech accuracy. This follow-up asks whether the same equality relation remains usable with incomplete information on both sides. It does not provide independent validation. Preserve the AV2 evidence, approved selection, attribution and restrictions. No leaderboard, scoring or version change.

Use only the [approved manifest](extreme-demo/agreement-input.json) at 188777516ffc783a036514c253b2825b70c52c9a, SHA-256 of canonical JSON plus LF `8d65a1b247a273e9a6b0d65b8ebadc779568c2ee71e060de562b6ffc5e508b58`. Recheck the exact AV2 raw digests, selections and split. Train once on clean public training items, 96 per class per channel. Evaluate on all 24 × 24 development pairs of 12 per class per channel. Speech Commands no/yes and UCI optical digits 0/1 encode the same binary alphabet. All 36,864 training labels and 576 evaluation labels equal +1 on agreement and −1 otherwise. Distinct speech keys, exact image deduplication, unknown visual writer overlap. No new raw acquisition, playback, redistribution, test split, identifier or per-item output.

### Interventions

Use the AV2 one-second waveform, fixed scale and zero padding. Evaluate clean once and audio-only mask, image-only mask and both masks for s = 0…19. For each item retain a uniformly selected contiguous quarter (4,000 samples) in place or one 16 × 16 image quadrant in row-major order. Zero everything else. Draw once per item via separate NumPy default_rng seeds 741000+s and 742000+s, integers(4, size=24). Share each view across all partners, conditions and models. The latent labels persist even if the retained view is silence, blank or perceptually ambiguous. This is a shift in support. No training with masks. Report zero-content counts. Use AV2 spectrum after masking, flattened bitmaps, then subtract each channel's own clean training mean and divide each centered row by max(L2 norm, 1e−12). The inputs include fixed preprocessing.

### Fixed estimators and checks

* Late fusion uses independent linear ridge fits on signed source labels. For each channel training Gram G and development-to-training linear kernel K, predict sign(K (G+I)⁻¹ y). Compare signs for equality. This control has component supervision and the comparison rule in advance.
* Early interaction learns on pair labels Y alone. Fit ridge on outer-product features, solving G_audio C G_visual + C = Y by symmetric eigendecomposition. Require max absolute residual below 1e−7. Predict sign(K_audio C K_visualᵀ). This has a multiplicative prior. All ridge penalties equal one on summed loss, zero intercept, ties positive.
* Additive linear ridge on concatenated features must be identically zero because all row and column target sums vanish. Verify that condition and report its constant-positive accuracy. Check the unregularized similarity control K_audio Y K_visualᵀ against the outer product of channel signed similarities (absolute tolerance 1e−7), then report its sign accuracy. No inverse in this control.
* Report the fraction of early decisions differing from late. Test exact sign separability via the rectangle identity P(i,j)P(0,0)=P(i,0)P(0,j). Count violating cells anchored at (0,0). A violation rules out two hard binary predictions followed by equality for that matrix. It cannot rule out real-valued late fusion. Even a positive early gain cannot establish general synergy or natural audiovisual understanding.
* For both ridge routes independently replace each complete raw channel by zero in turn, preprocess normally, require exactly 50% correctness with the other side intact or masked. Also permute audio rows relative to labels with default_rng(743000+s).permutation(24), s=0 for clean. This is a finite shuffle diagnostic, with accidental matches possible.

### Analysis and limits

Primary paired contrast is early minus late accuracy with both masks. Report all methods, both individual accuracies for late, co-correct and co-wrong counts, error cancellations, confusion matrices and clean contrasts. Check late hits = A V + (24−A)(24−V) for A and V correct items. Report how many draws have errors in each channel simultaneously. An operational challenge to both requires at least one such draw. This is an error check, not an estimate of perceptual uncertainty.

For 95% percentile intervals average cell correctness across fixed mask draws first. Use 5,000 crossed bootstrap replicates over speech keys and images independently within each class via AV2 resample (one default_rng(744000), speech first), shared across routes and interventions. Account for dependence of all 576 cells on just 24+24 source items. Draws are repeated perturbations, not independent datasets. Intervals condition on fitted models, items as sampling units, masks and this public development design. No multiplicity claims or tuning.

One single-thread CPU execution, 120 s timeout after source and synthetic unit-test checks. Stop on any failed gate. Record elapsed seconds for the input and evaluation path, no metered energy. Archive aggregate receipts only. No official score.
