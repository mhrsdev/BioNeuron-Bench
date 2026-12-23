# Development report

    SYNTHETIC FIXTURE ONLY. No measured model results.
    Official score unavailable. No eligibility or authentication.
    uncapped 95000.0000 | cap 100000.0000 | candidate 95000.0000
    Reason allocation_sum
    Candidate interval [95000.0, 95000.0]
    Limiting categories speed, resources
    Blockers none
    Missing cells 0

    Category                   Tested / expected     Points / budget
    online                      240 /  240        10000.0000 / 10000
    continual                   120 /  120        10000.0000 / 10000
    knowledge                   360 /  360        12000.0000 / 12000
    reasoning                   180 /  180        10000.0000 / 10000
    transfer                    120 /  120         8000.0000 /  8000
    multimodal                  240 /  240         8000.0000 /  8000
    adaptability                180 /  180         7000.0000 /  7000
    biological                  180 /  180        10000.0000 / 10000
    robustness                  120 /  120         5000.0000 /  5000
    speed                       180 /  180         2500.0000 /  5000
    resources                   120 /  120         2500.0000 /  5000
    scalability                 120 /  120         5000.0000 /  5000
    grand                        60 /   60         5000.0000 /  5000

    cognitive                  1000.0000 / 1000
    knowledge                  1000.0000 / 1000
    biological                 1000.0000 / 1000
    efficiency                 500.0000 / 1000
    scalability                1000.0000 / 1000
    single_neuron              N/A / 100000
    network                    N/A / 100000
    biophysical                N/A / 100000
    general                    95000.0000 / 100000

## Metadata, coverage, levels and intervals

    {
      "blockers": [],
      "bns": null,
      "candidate": 95000.0,
      "cap": 100000.0,
      "categories": {
        "adaptability": {
          "chance_compatible": false,
          "domain": "cognitive",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "budget": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "drift": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "reversal": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 7000.0,
          "required": 180,
          "signed": 1.0,
          "tested": 180,
          "weight": 7000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "biological": {
          "chance_compatible": null,
          "domain": "biological",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "events": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "spines": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "voltage": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 10000.0,
          "required": 180,
          "signed": 1.0,
          "tested": 180,
          "weight": 10000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "continual": {
          "chance_compatible": false,
          "domain": "cognitive",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "final": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "immediate": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 10000.0,
          "required": 120,
          "signed": 1.0,
          "tested": 120,
          "weight": 10000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "grand": {
          "chance_compatible": false,
          "domain": "cognitive",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "integrated": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 5000.0,
          "required": 60,
          "signed": 1.0,
          "tested": 60,
          "weight": 5000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "knowledge": {
          "chance_compatible": false,
          "domain": "knowledge",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "acquisition": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "correction": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "delayed": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "direct": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "interference": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "persistence": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 12000.0,
          "required": 360,
          "signed": 1.0,
          "tested": 360,
          "weight": 12000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "multimodal": {
          "chance_compatible": false,
          "domain": "cognitive",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "joint": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "spatial": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "temporal": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "waveform": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 8000.0,
          "required": 240,
          "signed": 1.0,
          "tested": 240,
          "weight": 8000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "online": {
          "chance_compatible": false,
          "domain": "cognitive",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "cold": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "few_shot": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "online": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "unlabeled": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 10000.0,
          "required": 240,
          "signed": 1.0,
          "tested": 240,
          "weight": 10000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "reasoning": {
          "chance_compatible": false,
          "domain": "cognitive",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "causal": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "composition": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "rules": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 10000.0,
          "required": 180,
          "signed": 1.0,
          "tested": 180,
          "weight": 10000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "resources": {
          "chance_compatible": false,
          "domain": "efficiency",
          "interval": [
            0.5,
            0.5
          ],
          "levels": {
            "inference": [
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5
            ],
            "learning": [
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5
            ]
          },
          "normalized": 0.5,
          "points": 2500.0,
          "required": 120,
          "signed": 0.5,
          "tested": 120,
          "weight": 5000,
          "worlds": [
            0.5,
            0.5,
            0.5,
            0.5,
            0.5
          ]
        },
        "robustness": {
          "chance_compatible": false,
          "domain": "cognitive",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "fault": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "noise": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 5000.0,
          "required": 120,
          "signed": 1.0,
          "tested": 120,
          "weight": 5000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "scalability": {
          "chance_compatible": false,
          "domain": "scalability",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "horizon": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "width": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 5000.0,
          "required": 120,
          "signed": 1.0,
          "tested": 120,
          "weight": 5000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        },
        "speed": {
          "chance_compatible": false,
          "domain": "efficiency",
          "interval": [
            0.5,
            0.5
          ],
          "levels": {
            "ready": [
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5
            ],
            "sustained": [
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5
            ],
            "update": [
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5,
              0.5
            ]
          },
          "normalized": 0.5,
          "points": 2500.0,
          "required": 180,
          "signed": 0.5,
          "tested": 180,
          "weight": 5000,
          "worlds": [
            0.5,
            0.5,
            0.5,
            0.5,
            0.5
          ]
        },
        "transfer": {
          "chance_compatible": false,
          "domain": "cognitive",
          "interval": [
            1.0,
            1.0
          ],
          "levels": {
            "generalization": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ],
            "transfer": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "normalized": 1.0,
          "points": 8000.0,
          "required": 120,
          "signed": 1.0,
          "tested": 120,
          "weight": 8000,
          "worlds": [
            1.0,
            1.0,
            1.0,
            1.0,
            1.0
          ]
        }
      },
      "classes": {
        "biophysical": null,
        "general": {
          "candidate": 95000.0,
          "domains": {
            "biological": 1000.0,
            "cognitive": 1000.0,
            "efficiency": 500.0,
            "knowledge": 1000.0,
            "scalability": 1000.0
          }
        },
        "network": null,
        "single_neuron": null
      },
      "coverage": {
        "tested": 2220
      },
      "domains": {
        "biological": {
          "interval": [
            1.0,
            1.0
          ],
          "normalized": 1.0,
          "per_1000": 1000.0,
          "signed": 1.0
        },
        "cognitive": {
          "interval": [
            1.0,
            1.0
          ],
          "normalized": 1.0,
          "per_1000": 1000.0,
          "signed": 1.0
        },
        "efficiency": {
          "interval": [
            0.5,
            0.5
          ],
          "normalized": 0.5,
          "per_1000": 500.0,
          "signed": 0.5
        },
        "knowledge": {
          "interval": [
            1.0,
            1.0
          ],
          "normalized": 1.0,
          "per_1000": 1000.0,
          "signed": 1.0
        },
        "scalability": {
          "interval": [
            1.0,
            1.0
          ],
          "normalized": 1.0,
          "per_1000": 1000.0,
          "signed": 1.0
        }
      },
      "eligible": false,
      "interval": [
        95000.0,
        95000.0
      ],
      "limiting": [
        "speed",
        "resources"
      ],
      "metadata": {
        "benchmark": "BNS13-D1",
        "failed_experiments": [],
        "limitations": [
          "Synthetic arithmetic. No execution evidence."
        ],
        "machine": {
          "cpu": "synthetic",
          "device_settings": "fixture",
          "gpu": null,
          "os": "fixture",
          "precision": "float64",
          "software": "fixture"
        },
        "measurements": {
          "capacity_facts": 1000000,
          "energy_j": 10.0,
          "error_rate": 0.0,
          "forgetting_curve": [
            0.0,
            0.0
          ],
          "latency_ms": {
            "p50": 1.0,
            "p95": 1.0,
            "p99": 1.0
          },
          "learning_curve": [
            0.75,
            1.0
          ],
          "overclock": [
            {
              "accuracy": 1.0,
              "bytes": 1048576,
              "joules": 1.0,
              "mode": "eco",
              "wall_s": 10.0
            },
            {
              "accuracy": 1.0,
              "bytes": 1048576,
              "joules": 1.0,
              "mode": "normal",
              "wall_s": 10.0
            },
            {
              "accuracy": 1.0,
              "bytes": 1048576,
              "joules": 1.0,
              "mode": "boost",
              "wall_s": 10.0
            },
            {
              "accuracy": 1.0,
              "bytes": 1048576,
              "joules": 1.0,
              "mode": "turbo",
              "wall_s": 10.0
            },
            {
              "accuracy": 1.0,
              "bytes": 1048576,
              "joules": 1.0,
              "mode": "extreme",
              "wall_s": 10.0
            },
            {
              "accuracy": 1.0,
              "bytes": 1048576,
              "joules": 1.0,
              "mode": "adaptive",
              "wall_s": 10.0
            }
          ],
          "ram_peak_bytes": 1048576,
          "vram_peak_bytes": null
        },
        "model": {
          "architecture": "arithmetic only",
          "class": "general",
          "config_sha256": "3333333333333333333333333333333333333333333333333333333333333333",
          "external_classifier": false,
          "external_memory": false,
          "git_commit": "1111111111111111111111111111111111111111",
          "gradient": false,
          "learning": "simulated",
          "model_sha256": "2222222222222222222222222222222222222222222222222222222222222222",
          "name": "Synthetic fixture",
          "neurons": 1,
          "parameters": 1,
          "pretraining": "none",
          "synapses": 1,
          "version": "1"
        },
        "profile": {
          "budget": {
            "bytes": 67108864,
            "joules": 20,
            "seconds": 100
          },
          "feedback": "scripted",
          "overclock_settings": "six mandatory modes",
          "policy": "not a participant",
          "track": "synthetic controls"
        },
        "review_status": "reviewed",
        "test_date": "2026-01-01",
        "unsupported": []
      },
      "missing": [],
      "official": false,
      "precommit_sha256": "9cc2b6ff28c1f30d8311853a8f0161acf2761fc7df7446065ef231bba6822316",
      "reason": "allocation_sum",
      "reference_sha256": "4ca953ec91accd825fe265103a61b7efd4a48eeeed7f593230f35f77cc2de427",
      "review_sha256": "3c949c3ff0a0792571ad839759d4e91c29cba0efddbb420eba123072e6b3ec00",
      "submission_sha256": "acff096f69f0b8219427338c9ed0c712e6302bde84ebb7df9060da575a1f4185",
      "uncapped": 95000.0,
      "version": "BNS13-D1"
    }
