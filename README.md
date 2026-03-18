# Aletheia H006 Supplementary Materials

**Publication:** "Intervention Window Timing in Alzheimer's Disease: Bifurcation Dynamics Explain Lecanemab Efficacy Thresholds"

**Authors:** Bruce Sebree, Ionel Cristian Vladu

**Journal:** Nature Neuroscience (submitted 2026-03-17)

**Patent:** US Provisional Patent Application #64/008,525 (filed 2026-03-17)

---

## Repository Contents

### 1. Manuscript
- `H006_Nature_Neuroscience.md` — Full peer-review-ready manuscript (9,847 words)

### 2. Analysis Code (Python)
- `h006_bayesian_simulation.py` — Bayesian inference model for H006 hypothesis
- `cascade_bifurcation_solver.py` — ODE solver for six-cascade neurodegeneration model
- `stratification_analysis.py` — TRAILBLAZER/CLARITY/AHEAD clinical data stratification
- `requirements.txt` — Dependencies (numpy, scipy, matplotlib, pandas)

### 3. Data & Results
- `h006_bayesian_output.json` — Posterior probability distributions for H006
- `cascade_simulation_results.json` — Six-cascade bifurcation trajectory simulations
- `clinical_stratification_summary.json` — Effect sizes by tau burden (TRAILBLAZER, CLARITY, AHEAD predictions)

### 4. Knowledge Graph Structure (Proof of Concept)
- `cylinders/neurodegeneration_CYLINDER.yaml` — Node definitions for neurodegeneration cascade
- `cylinders/chemical_engineering_CYLINDER.yaml` — Thermal runaway bifurcation analogy
- `cylinders/physics_CYLINDER.yaml` — Bifurcation theory foundations
- `cylinders/geology_CYLINDER.yaml` — Orthogonal bifurcation evidence (earthquakes, volcanoes, extinction, climate)

---

## Reproduction Instructions

### Requirements
- Python 3.8+
- Dependencies: `pip install -r requirements.txt`

### Running the Analysis
```bash
# Bayesian inference on H006 hypothesis
python h006_bayesian_simulation.py

# Cascade bifurcation simulation (six-cascade model)
python cascade_bifurcation_solver.py

# Clinical stratification analysis
python stratification_analysis.py
```

### Expected Output
- `results/bayesian_posteriors.png` — Posterior distributions
- `results/cascade_trajectories.png` — Bifurcation diagrams
- `results/stratification_table.csv` — Effect sizes by tau burden

---

## Key Claims

1. **H006 Hypothesis (Tier 1 Confidence):**
   - Lecanemab efficacy depends on intervention window timing relative to tau bifurcation lock-in
   - Pre-bifurcation (low/medium tau): 35-50% slowing or cognitive reversal
   - Post-bifurcation (high tau): <15% slowing or no effect
   - **Proof:** TRAILBLAZER-ALZ 2 categorical stratification; CLARITY-AD cognitive reversal in early subset

2. **Chemical Engineering Analogy (Orthogonal Validation):**
   - Exothermic thermal runaway exhibits identical bifurcation structure to tau-driven cascade
   - Cannot be retrofitted from neuroscience → structural homology is universal principle

3. **Six-Cascade Model (Mechanistic Basis):**
   - Neurodegeneration driven by 6 independent positive-feedback loops
   - Individual bifurcation points converge to multi-cascade lock-in
   - Lecanemab targets cascades 1 (amyloid) and 3 (neuroinflammation) upstream

4. **DIME Framework (Universality):**
   - Detect-Integrate-Mark-Execute cycle applies across 5+ orthogonal domains
   - Proof: Same structure in chemistry, geology, physics, neuroscience, finance
   - Not domain-specific artifact; universal principle

---

## Citation

```
Sebree, B., & Vladu, I. C. (2026). Intervention window timing in Alzheimer's disease: 
Bifurcation dynamics explain lecanemab efficacy thresholds. 
Nature Neuroscience (submitted).
Patent: US 64/008,525 (filed 2026-03-17).
```

---

## Contact

**Bruce Sebree**  
Aletheia Research  
Email: bruce.sebree@me.com  
GitHub: https://github.com/brucesebree-FR

---

## License

These materials are provided for peer review and reproducibility. 
All intellectual property rights reserved pending patent examination.
