#!/usr/bin/env python3
"""
H006 Neurodegeneration Pathway Pilot (Step 8)
Apply schema v1.9 to 10 H006-related edges

Tests system on higher-stakes edges (clinical data, bifurcation predictions)
"""

import yaml
import json
from typing import Dict, List, Tuple, Any
from datetime import datetime
from edge_query_engine import EdgeQueryEngine
from bayesian_inference import BayesianInferenceEngine


class H006Pilot:
    """Pilot program for H006 neurodegeneration pathway"""
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.query_engine = EdgeQueryEngine(verbose=verbose)
        self.test_fixtures: Dict[str, Any] = {}
        self.results: Dict[str, Any] = {}
        self.anomalies_found: List[str] = []
        self.start_time = None
        self.end_time = None
    
    def load_test_fixtures(self, filepath: str) -> int:
        """Load H006 test fixtures"""
        try:
            with open(filepath, 'r') as f:
                docs = list(yaml.safe_load_all(f))
            
            data = docs[0] if docs else {}
            
            if 'test_fixtures' in data:
                # Filter for H006 edges (those in medicine cylinder)
                all_fixtures = data['test_fixtures']
                self.test_fixtures = {
                    k: v for k, v in all_fixtures.items()
                    if 'h006' in k.lower() or v.get('cylinder') == 'medicine'
                }
                
                if self.verbose:
                    print(f"Loaded {len(self.test_fixtures)} H006 test fixtures")
                return len(self.test_fixtures)
            else:
                print(f"No 'test_fixtures' found in {filepath}")
                return 0
        
        except Exception as e:
            print(f"Error loading test fixtures: {str(e)}")
            return 0
    
    def load_templates(self, filepath: str) -> Dict[str, Any]:
        """Load bifurcation evidence templates"""
        try:
            with open(filepath, 'r') as f:
                docs = list(yaml.safe_load_all(f))
            
            data = docs[0] if docs else {}
            
            if 'evidence_templates' in data:
                return data['evidence_templates']
        
        except Exception as e:
            print(f"Error loading templates: {str(e)}")
        
        return {}
    
    def run_pilot(self, fixtures_path: str, templates_path: str) -> Tuple[bool, str]:
        """
        Run H006 pilot.
        
        Returns: (success, summary_report)
        """
        self.start_time = datetime.now()
        
        # Load data
        num_fixtures = self.load_test_fixtures(fixtures_path)
        if num_fixtures == 0:
            return False, "No H006 test fixtures loaded"
        
        templates = self.load_templates(templates_path)
        
        if self.verbose:
            print(f"\n{'='*70}")
            print(f"H006 NEURODEGENERATION PATHWAY PILOT - STEP 8")
            print(f"{'='*70}")
            print(f"Fixtures (H006 edges): {num_fixtures}")
            print(f"Templates: {len(templates)}")
        
        # Process each fixture
        successful = 0
        failed = 0
        
        for edge_id, fixture in self.test_fixtures.items():
            try:
                result = self._process_fixture(edge_id, fixture, templates)
                self.results[edge_id] = result
                
                if result['status'] == 'success':
                    successful += 1
                    if result['anomalies']:
                        self.anomalies_found.append(edge_id)
                else:
                    failed += 1
            
            except Exception as e:
                failed += 1
                self.results[edge_id] = {
                    'status': 'error',
                    'error': str(e)
                }
                if self.verbose:
                    print(f"✗ {edge_id}: {str(e)}")
        
        self.end_time = datetime.now()
        
        # Generate report
        report = self._generate_report(successful, failed)
        
        if self.verbose:
            print(report)
        
        return failed == 0, report
    
    def _process_fixture(self, edge_id: str, fixture: Dict, templates: Dict) -> Dict:
        """Process a single H006 fixture"""
        
        # Extract test data
        prior = self._build_prior_from_fixture(fixture)
        test_evidence = fixture.get('test_evidence', [])
        
        if not test_evidence:
            return {
                'status': 'skip',
                'reason': 'No test evidence'
            }
        
        # Apply each piece of evidence
        engine = BayesianInferenceEngine(verbose=False)
        posteriors = []
        kl_divergences = []
        all_anomalies = []
        
        for evidence_item in test_evidence:
            template_name = evidence_item.get('template')
            strength = evidence_item.get('strength', 1.0)
            reasoning = evidence_item.get('reasoning', '')
            
            # Get likelihoods from template
            if template_name and template_name in templates:
                template = templates[template_name]
                likelihoods = template.get('likelihoods', {})
            else:
                likelihoods = evidence_item.get('likelihoods', {})
            
            if not likelihoods:
                continue
            
            # Run update
            current_prior = posteriors[-1] if posteriors else prior
            posterior, metadata = engine.update(
                prior_dist=current_prior,
                evidence_likelihoods=likelihoods,
                strength=strength,
                edge_id=edge_id,
                reasoning=reasoning
            )
            
            posteriors.append(posterior)
            kl_divergences.append(metadata.kl_divergence)
            if metadata.anomalies:
                all_anomalies.extend(metadata.anomalies)
        
        # Get final posterior
        final_posterior = posteriors[-1] if posteriors else prior
        final_kl = kl_divergences[-1] if kl_divergences else 0.0
        
        return {
            'status': 'success',
            'prior': prior,
            'final_posterior': final_posterior,
            'kl_divergence': final_kl,
            'anomalies': all_anomalies,
            'evidence_count': len(test_evidence)
        }
    
    def _build_prior_from_fixture(self, fixture: Dict) -> Dict[str, float]:
        """Extract prior distribution from fixture"""
        
        # Try bifurcation_type
        dist = fixture.get('bifurcation_type_distribution')
        if dist:
            return dist
        
        # Fallback: current type
        current_type = fixture.get('current_bifurcation_type')
        if current_type and current_type != 'UNDEFINED':
            return {current_type: 0.80, 'other': 0.20}
        
        # Fallback: uniform
        return {'fold': 0.33, 'hopf': 0.33, 'transcritical': 0.34}
    
    def _generate_report(self, successful: int, failed: int) -> str:
        """Generate H006 pilot summary report"""
        total = successful + failed
        duration = (self.end_time - self.start_time).total_seconds()
        
        report = f"""
{'='*70}
H006 NEURODEGENERATION PILOT - RESULTS
{'='*70}

Summary:
  Total edges: {total}
  Successful: {successful}
  Failed: {failed}
  Anomalies flagged: {len(self.anomalies_found)}
  Duration: {duration:.3f}s

Anomalies by edge:
"""
        
        if self.anomalies_found:
            for edge_id in self.anomalies_found:
                result = self.results[edge_id]
                anomalies = result.get('anomalies', [])
                report += f"  {edge_id}:\n"
                for anom in anomalies:
                    report += f"    - {anom}\n"
        else:
            report += "  None detected\n"
        
        # Statistics
        kl_divs = [r['kl_divergence'] for r in self.results.values() 
                   if r.get('status') == 'success']
        
        if kl_divs:
            report += f"""
KL Divergence Statistics:
  Mean: {sum(kl_divs) / len(kl_divs):.4f}
  Min: {min(kl_divs):.4f}
  Max: {max(kl_divs):.4f}
  Median: {sorted(kl_divs)[len(kl_divs)//2]:.4f}

Clinical Edge Behavior:
  This pathway is under clinical scrutiny (H006 trial data).
  System stability is critical.
"""
            
            high_kl = sum(1 for kl in kl_divs if kl > 0.30)
            very_high_kl = sum(1 for kl in kl_divs if kl > 0.50)
            
            report += f"  KL divergence > 0.30: {high_kl}/{len(kl_divs)}\n"
            report += f"  KL divergence > 0.50: {very_high_kl}/{len(kl_divs)}\n"
            
            if failed == 0 and high_kl == 0:
                report += "  ✓ READY FOR FULL GRAPH: Excellent stability\n"
            elif failed == 0 and high_kl <= 1:
                report += "  ✓ READY FOR FULL GRAPH: Acceptable stability\n"
            elif failed == 0:
                report += "  ⚠ CAUTION: Some instability detected\n"
            else:
                report += "  ✗ NOT READY: Fix failures before full graph\n"
        
        report += f"\n{'='*70}\n"
        return report
    
    def save_results(self, filepath: str):
        """Save H006 pilot results"""
        output = {
            'timestamp': datetime.now().isoformat(),
            'pilot': 'H006_neurodegeneration',
            'total_edges': len(self.results),
            'anomalies_found': len(self.anomalies_found),
            'anomaly_edges': self.anomalies_found,
            'results': self.results
        }
        
        with open(filepath, 'w') as f:
            json.dump(output, f, indent=2, default=str)
        
        print(f"Results saved to {filepath}")


def main():
    """Run H006 pilot"""
    pilot = H006Pilot(verbose=True)
    
    success, report = pilot.run_pilot(
        fixtures_path='knowledge/schema/validation/test_fixtures.yaml',
        templates_path='knowledge/schema/evidence_templates/bifurcation_templates.yaml'
    )
    
    # Save results
    pilot.save_results('knowledge/oracle/h006_pilot_results.json')
    
    return 0 if success else 1


if __name__ == '__main__':
    exit(main())
