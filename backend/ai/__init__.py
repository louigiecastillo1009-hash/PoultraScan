"""Task-routed multi-agent AI layer.

Deterministic Python owns measurements, health rules and market readiness. The
agents here only (a) observe, (b) review observations and (c) verify them; they
can lower an observation's certainty but never add a finding, confirm a disease
or change a measurement.
"""
