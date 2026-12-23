# Participation rules · draft

The unit of comparison is a task, split, track, resource envelope, hardware class and protocol revision. Freeze these together before any final run. The same submission may qualify under multiple rule sets only after a separate audit of each claim. Publish results in separate tables. There is no cross-track champion.

## Track eligibility

| Track | Requirement |
|---|---|
| A · Open Architecture | Disclose every stage, learned component, external model and dependency, including the readout. |
| B · Pure Spiking Network | Spike events must determine the decision through a declared fixed rule such as count or latency. No external or learned nonspiking classifier. Publish how ties and silence are resolved. |
| C · Gradient-Free Learning | No backpropagation, surrogate gradients, numerical gradient estimation or hidden gradient-trained stage. Document the update equations and provenance of initial parameters. |
| D · Online Learning | Commit each prediction before feedback. Observe the agreed one-pass stream and fixed memory policy. Never inspect future examples. Declare replay buffers and feedback delays. |
| E · Biological Neurons | Specify biophysical equations, units, discretization, sources, species, uncertainty and validation against independent references. Identify synthetic assumptions and unsupported mechanisms. |
| F · Raw Input | Accept the agreed sensor-level input. Only frozen format decoding and agreed unit conversion precede the system. No handcrafted features, external embeddings or engineered front end. |
| G · Equal Resource Budget | Enforce identical predeclared ceilings for compute, memory, training, tuning and inference. Report consumption and violations. |
| H · Unlimited Architecture | Allow disclosed architectural complexity and resource differences. Report the full cost. Safety ceilings and integrity rules still apply. |

Match hardware, numerical precision, inputs, feedback, training exposure and measurement boundaries. Report unmatched systems separately. No advantage may be inferred from a lower cost that omits a required stage.

## Before freeze

Disclose source revision, build and artifact hashes, dependencies and licenses, data provenance, preprocessing, training history, tuning budget, prior access, seeds, architecture, updates, pretrained components, feature extraction, readout, auxiliary models, external services used during development, resource needs, conflicts and failed attempts. A judge resolves ambiguities in writing before locking entries. Hidden components are disqualifying even in Track H.

## Prohibited conduct

- Accessing answers early, learning or memorizing final answers, tuning on hidden feedback, hardcoding outputs or caching answers across examples or runs. Declared Track D state may only follow the authorized feedback policy.
- Using IDs, ordering artifacts, filenames, speaker or source metadata, seeds, clocks or other side information to infer a target.
- Reading judge files, contacting a network, another participant or an external process, communicating out of band, or interfering with isolation, instrumentation, clocks or resource accounting.
- Altering predictions after commitment, modifying scores, replacing an artifact after freeze, making unversioned changes or hiding pretraining, classifiers or external models.
- Omitting failed attempts, running outside the recorded schedule, selecting favorable seeds or stopping because a preliminary score looks good.

## Review and appeal

Record every launch, including invalid and interrupted attempts. Preserve evidence. A malformed result receives the prespecified failure treatment. Suspected misconduct triggers quarantine and independent review. Notify the participant of the rule, evidence and proposed action without exposing other entries or hidden labels. Confirmed material violations disqualify the affected submission. Publish a redacted rationale and any corrections.

Participants may appeal with the run receipt and a reproducible explanation within 14 calendar days of notice under this proposed policy. A reviewer uninvolved in the original decision must assess the preserved evidence and record a written outcome. Infrastructure failures may justify a new equivalent paired block for all affected entries with fresh common seeds and archived failures. No unilateral retry or selective replacement. Amendments require a new revision, agreement and audit before use.
