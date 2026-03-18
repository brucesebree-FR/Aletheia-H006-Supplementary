#!/usr/bin/env python3
"""
Cascade Bifurcation Solver for Neurodegeneration Model

Six independent positive-feedback cascades:
1. Amyloid aggregation
2. Tau phosphorylation  
3. Neuroinflammation
4. Mitochondrial dysfunction
5. Proteostasis failure
6. Excitotoxicity

Each cascade has bifurcation point. Neurodegeneration locks in when 3+ cascades post-bifurcation.

Author: Bruce Sebree (Aletheia Research)
Date: 2026-03-17
"""

import numpy as np
from scipy.integrate import odeint
import json
import matplotlib.pyplot as plt
from datetime import datetime

class CascadeBifurcationModel:
    """Coupled ODE model for six-cascade neurodegeneration with bifurcation detection."""
    
    def __init__(self, tau_burden_initial=0.1, amyloid_initial=0.15):
        """
        Initialize cascade model.
        
        Args:
            tau_burden_initial: Initial tau Braak stage (0-6 scale)
            amyloid_initial: Initial amyloid burden (0-1 scale)
        """
        self.tau0 = tau_burden_initial
        self.amyloid0 = amyloid_initial
        
        # Cascade bifurcation thresholds (normalized 0-1 scale)
        self.bifurcation_thresholds = {
            'amyloid': 0.7,           # Cascade 1: Amyloid oligomer nucleation
            'tau': 0.65,              # Cascade 2: Tau Braak stage III-IV
            'neuroinflammation': 0.6, # Cascade 3: Microglial activation dominance
            'mitochondrial': 0.75,    # Cascade 4: ROS accumulation
            'proteostasis': 0.72,     # Cascade 5: UPS/autophagy overwhelm
            'excitotoxicity': 0.68    # Cascade 6: Glutamate homeostasis failure
        }
        
        # Feedback coupling matrix (how each cascade drives others)
        self.coupling = {
            'amyloid_to_neuroinflammation': 0.3,
            'tau_to_neuroinflammation': 0.4,
            'neuroinflammation_to_tau': 0.25,
            'tau_to_mitochondrial': 0.2,
            'excitotoxicity_to_tau': 0.15
        }
        
        self.bifurcation_status = {}
        self.lock_in_time = None
        
    def model_equations(self, y, t):
        """
        Six coupled ODEs representing cascade dynamics.
        
        State vector y = [amyloid, tau, neuroinflammation, mitochondrial, proteostasis, excitotoxicity]
        """
        amyloid, tau, neuroinflamm, mitochondrial, proteostasis, excitotox = y
        
        # Cascade 1: Amyloid aggregation (nucleation-dependent)
        # Feedback: oligomers seed further aggregation
        amyloid_rate = 0.05 * amyloid * (1 - amyloid) + 0.02 * amyloid**2
        
        # Cascade 2: Tau phosphorylation (kinase-driven)
        # Feedback: phosphorylated tau recruits more kinases
        tau_rate = 0.04 * tau * (1 - tau) + 0.015 * neuroinflamm * tau + 0.01 * excitotox * tau
        
        # Cascade 3: Neuroinflammation (cytokine amplification)
        # Feedback: cytokines recruit more microglia; driven by amyloid + tau
        neuroinflamm_rate = 0.03 * (amyloid + tau) * (1 - neuroinflamm) + 0.02 * neuroinflamm * (1 - neuroinflamm)
        
        # Cascade 4: Mitochondrial dysfunction (ROS positive feedback)
        # Feedback: damaged mitochondria release more ROS
        mitochondrial_rate = 0.035 * mitochondrial * (1 - mitochondrial) + 0.015 * tau * mitochondrial
        
        # Cascade 5: Proteostasis failure (chaperone exhaustion)
        # Feedback: misfolded protein triggers ER stress → more misfolding
        proteostasis_rate = 0.03 * (tau + amyloid) * (1 - proteostasis) + 0.01 * proteostasis * (1 - proteostasis)
        
        # Cascade 6: Excitotoxicity (glutamate accumulation)
        # Feedback: excess glutamate damages reuptake machinery
        excitotox_rate = 0.025 * neuroinflamm * (1 - excitotox) + 0.01 * excitotox * (1 - excitotox)
        
        return [amyloid_rate, tau_rate, neuroinflamm_rate, mitochondrial_rate, proteostasis_rate, excitotox_rate]
    
    def simulate(self, t_max=30, points=300, intervention_time=None, intervention_target=None):
        """
        Simulate cascade dynamics over time.
        
        Args:
            t_max: Maximum simulation time (years)
            points: Number of time points to sample
            intervention_time: Time to apply intervention (years), if any
            intervention_target: Which cascade to target ('amyloid' for lecanemab)
        
        Returns:
            t: Time array
            y: State trajectories
        """
        t = np.linspace(0, t_max, points)
        
        # Initial state
        y0 = [self.amyloid0, self.tau0, 0.1, 0.08, 0.12, 0.05]
        
        # Integrate ODE
        solution = odeint(self.model_equations, y0, t)
        
        # Apply intervention if specified
        if intervention_time is not None and intervention_target == 'amyloid':
            intervention_idx = np.argmin(np.abs(t - intervention_time))
            # Lecanemab reduces amyloid oligomers
            solution[intervention_idx:, 0] *= 0.6  # 40% reduction
            # Reduced amyloid also reduces neuroinflammation
            solution[intervention_idx:, 2] *= 0.85
            
            # Re-integrate from intervention point
            y_intervention = solution[intervention_idx]
            t_after = t[intervention_idx:]
            solution_after = odeint(self.model_equations, y_intervention, t_after)
            solution[intervention_idx:] = solution_after
        
        # Detect bifurcation crossings
        self.detect_bifurcations(t, solution)
        
        return t, solution
    
    def detect_bifurcations(self, t, y):
        """Detect when each cascade crosses its bifurcation threshold."""
        cascade_names = ['amyloid', 'tau', 'neuroinflammation', 'mitochondrial', 'proteostasis', 'excitotoxicity']
        
        bifurcations_crossed = 0
        
        for i, (cascade_name, threshold) in enumerate(self.bifurcation_thresholds.items()):
            crossed = False
            cross_time = None
            
            for j, state in enumerate(y[:, i]):
                if state > threshold and not crossed:
                    crossed = True
                    cross_time = t[j]
                    bifurcations_crossed += 1
                    
            self.bifurcation_status[cascade_name] = {
                'crossed': crossed,
                'cross_time': cross_time,
                'threshold': threshold,
                'final_state': y[-1, i]
            }
        
        # Neurodegeneration locks in when 3+ cascades post-bifurcation
        if bifurcations_crossed >= 3:
            self.lock_in_time = t[np.where([y[j, i] > self.bifurcation_thresholds[name] for i, name in enumerate(cascade_names)])[0][0]]
    
    def report_bifurcations(self):
        """Print bifurcation status report."""
        print("\n" + "="*60)
        print("BIFURCATION STATUS REPORT")
        print("="*60)
        
        bifurcations_crossed = sum(1 for s in self.bifurcation_status.values() if s['crossed'])
        
        for cascade_name, status in self.bifurcation_status.items():
            state = "POST-BIFURCATION" if status['crossed'] else "PRE-BIFURCATION"
            print(f"\n{cascade_name.upper()}")
            print(f"  Status: {state}")
            if status['crossed']:
                print(f"  Crossed at t={status['cross_time']:.2f} years")
            print(f"  Final state: {status['final_state']:.3f} (threshold: {status['threshold']:.3f})")
        
        print(f"\nCASCADES POST-BIFURCATION: {bifurcations_crossed}/6")
        
        if bifurcations_crossed >= 3:
            print(f"\n*** NEURODEGENERATION LOCKED IN AT t={self.lock_in_time:.2f} years ***")
        else:
            print(f"\nSYSTEM STILL REVERSIBLE (need 3+ cascades post-bifurcation for lock-in)")
        
        print("="*60 + "\n")
    
    def to_json(self):
        """Export bifurcation results to JSON."""
        return {
            'timestamp': datetime.now().isoformat(),
            'bifurcation_thresholds': self.bifurcation_thresholds,
            'bifurcation_status': self.bifurcation_status,
            'lock_in_time': self.lock_in_time,
            'bifurcations_crossed': sum(1 for s in self.bifurcation_status.values() if s['crossed'])
        }


def main():
    """Run simulations comparing pre-bifurcation vs post-bifurcation intervention."""
    
    print("NEURODEGENERATION CASCADE BIFURCATION MODEL")
    print("="*60)
    
    # Scenario 1: Pre-bifurcation intervention (low tau burden, early detection)
    print("\nSCENARIO 1: PRE-BIFURCATION INTERVENTION (Low Tau, Early MCI)")
    print("-"*60)
    model_early = CascadeBifurcationModel(tau_burden_initial=0.30, amyloid_initial=0.40)
    t_early, y_early = model_early.simulate(t_max=25, intervention_time=3, intervention_target='amyloid')
    model_early.report_bifurcations()
    
    # Scenario 2: Post-bifurcation intervention (high tau burden, late MCI/dementia)
    print("\nSCENARIO 2: POST-BIFURCATION INTERVENTION (High Tau, Late MCI)")
    print("-"*60)
    model_late = CascadeBifurcationModel(tau_burden_initial=0.65, amyloid_initial=0.75)
    t_late, y_late = model_late.simulate(t_max=15, intervention_time=2, intervention_target='amyloid')
    model_late.report_bifurcations()
    
    # Export results
    results = {
        'early_intervention': model_early.to_json(),
        'late_intervention': model_late.to_json()
    }
    
    with open('/Users/brucesebree/.openclaw/workspace/supplementary/cascade_simulation_results.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print("\nResults exported to cascade_simulation_results.json")


if __name__ == '__main__':
    main()
