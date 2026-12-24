# POS1 • Participant evidence and the five-domain scope

## Registered question

Can a reader distinguish an omitted track, a submitted decline and an adjudicated benchmark result? The [CX7 index](PARTICIPANT_SUMMARY.md) originally covered CX2, CX4, CX5 and CX6. The later CX8 extension adds rows only when that track is present. An index without CX8 has no row stating its absence. [SC1](RELEASE_SCOPE.md) separately lists public examples related to required endpoints. Those examples are not results for the participant.

Add a separate report beside the original index. Always display CX2, CX4, CX5, CX6 and CX8. Keep a track absent if the verified plan has no folder for it. A missing folder promised by the plan is an error. Within a present track, distinguish fully tested groups, partially tested groups and groups whose entire schedule was declined. A tested lifetime abstaining on every decision remains tested. Never substitute a zero for unavailable accuracy. Count groups only within their original grain. Do not pool overlapping measures or turn group counts into scores.

## Evidence contract

* Require the prior CX7 plan digest from outside the report. Recreate and verify all four CX7 exports from the underlying bundle and approved input route, including original scope and source pins. Verify the installed SC1 package lock and bundled reference metadata. Read submitted source as data only. No submitted models or user scripts run. No hidden or private data.
* List all 37 endpoint families across twelve levels, five domains and 2,220 requested replicate slots exactly once. Show available participant panels as topic links only. Links neither satisfy a cell nor match its levels or sample sizes. Expose the gaps and blockers, including the lack of accepted evidence for biological and efficiency claims. Missing integrated support does not imply the absence of separate development tools.
* Emit and independently recheck canonical JSON, CSV, Markdown and HTML. Reject a changed plan, altered report, malformed metadata, wrong scope, or rewritten status even if a presentation digest is updated. Keep every copy unranked and preserve the original reports.
* Test omitted CX8, unsupported, partial and complete groups, abstention and artifact mutations. Use small synthetic decline-only CX5 and CX8 fixtures with no model predictions, plus the retained CX8 report under its original installation if available. Require that the newer, differently locked installation rejects that report. No retraining, new datasets or combining evidence across different locks. One CPU thread and 240 seconds per invocation.

## Make a report from an existing index

Use the [checkout tool](../audit/participant_scope.py) with the same installed development revision that produced the [participant index](PARTICIPANT_SUMMARY.md). A bundle containing CX8 requires a matching evaluator with continual support. The [offline recovery check](PARTICIPANT_RECOVERY.md) also verified an older CX2-only bundle under its original pre-CX8 evaluator. Preserve the original bundle, plan, index folder and externally retained digest printed by `participant summary pin`. The digest is over canonical plan content. Hashing the plan file including the trailing newline yields a different value.

From the trusted checkout with a fresh destination outside the inputs, run

```sh
python -I -B audit/participant_scope.py build bundle plan.json out coverage --expect "$PIN"
python -I -B audit/participant_scope.py verify bundle plan.json out coverage --expect "$PIN"
```

For CX6 provide the original permitted input route on both invocations with `--local DIRECTORY` or `--av2 ZIP DIGITS INPUT` as documented in [paired inputs](PARTICIPANT_PAIRS.md). The command replays verifiers and reads source files as bytes. It never imports a submission. A successful check means the artifacts agree with this installed schedule, declared inventory and retained plan. It does not prove authorship, shared weights, execution isolation or honest telemetry. Use stable local files and an independently reviewed installation. A different SC1 scope requires going back to the matching reviewed environment, even if its displayed package version is identical. Do not rewrite the plan to remove the check.

Open `coverage/index.html` or `coverage/scope.md` for the two tables. `scope.csv` contains 13 group rows followed by 444 endpoint rows. `scope.json` also carries the domain counts, precise per-level requirements, blockers, scope, pin and index digest. Verification rejects extra files or changed bytes in either the CX7 exports or the new report. The underlying verifiers set limits on the evidence that can be checked, particularly aggregate-only paired results. SC1 checks installed package content and its embedded evidence inventory here. Checking the original public files separately requires [checkout verification](RELEASE_SCOPE.md).

## Read the two tables separately

The first table shows five track subtotals and eight native panels. A subtotal marked **mixed** contains multiple group states. A single **partial** group means some scheduled worlds or lifetimes supplied evidence and others did not. Absence leaves the group's counts blank. An unsupported group has a declared schedule but no completed trials. Tested groups may include incorrect answers and abstentions. For actual performance denominators, use the original CX7 rows and source reports.

The second table is a requirements checklist. Its topic references are a fixed navigation aid shown even when a panel is absent. Check the first table for availability. A related component never fills a benchmark slot.

| Domain | Required endpoint-level rows | Participant topics and remaining gaps |
|---|---:|---|
| Cognitive | 252 | CX4 interventions, CX5 temporal tasks, CX6 crossed inputs, CX8 continual phases and CX2 endurance cover components. Neither the five-stage trial nor separate X1a records certify the integrated trajectory. |
| Knowledge | 72 | CX8 tests edits in task families. It cannot establish the independent fact loads, persistence or full correction protocol. |
| Biological | 36 | No matched unit-bearing participant evidence in the index. [DB1](DENDRITIC_CONTROLS.md) is synthetic. The [recording pilots](MEASURED_COHORT.md) stopped before held evaluation. |
| Efficiency | 60 | Local telemetry does not establish common hardware, workload, calibrated clocks and attributable energy. |
| Scalability | 24 | CX4 address loads illustrate retention. They do not cover the complete width and horizon scaling grid. |

The AS1 autonomous forecast is visible as its own panel. There is no separate D1 autonomous endpoint. [X1a](X1A_COMPLETE.md) and [resource switching](RESOURCE_SWITCH.md) retain their independent checks outside this bundle. No combined score is produced.

## Verified regression

The [four synthetic checks](../tests/test_participant_scope.py) passed on the CP2 all-extras installation. In a CX5-only decline fixture, CX7 had no CX8 row. POS1 displayed CX8 as absent and all 48 CX5 groups as unsupported. A separate CX8 decline fixture showed 180 unsupported groups. A controlled mixed fixture confirmed that a completed all-abstention lifetime remains tested with undefined conditional accuracy. Independent edits to status, index CSV, source, plan pin and installed scope were rejected.

The [retained CX8 example](PARTICIPANT_CONTINUAL.md) was then replayed twice for build and verification with its matching original installation. The two canonical POS1 digests were identical at `7daf7a55d5e6a9c40ca77ac2080db514f4fda4de40edb52039fe33b39242ec56`. All 60 CL1 and 120 CL2 phase groups were tested. CX2, CX4, CX5 and CX6 were absent. The newer CP2 installation rejected the retained plan because its scope differs. No participant predictions were generated. All 2,220 requested slots remain unadjudicated.
