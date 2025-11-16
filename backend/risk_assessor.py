"""
Risk Assessment Service for ClauseCare
Provides rule-based risk scoring with placeholder for ML model integration
"""

import re
import uuid
from typing import Dict, List, Optional, Tuple
from datetime import datetime


class RiskAssessor:
    """
    Rule-based risk assessment for legal clauses
    Designed to be replaced with ML model while maintaining same API
    """
    
    # Risk keywords by category
    RISK_KEYWORDS = {
        'high': [
            'terminate', 'termination', 'liability', 'indemnif', 'penalty', 'penalties',
            'breach', 'default', 'arbitration', 'litigation', 'dispute', 'force majeure',
            'warranty', 'warranties', 'exclusive', 'non-compete', 'confidential',
            'intellectual property', 'damages', 'limitation of liability'
        ],
        'medium': [
            'payment', 'fee', 'compensation', 'delivery', 'timeline', 'deadline',
            'obligation', 'duty', 'responsibility', 'notice', 'amendment',
            'modification', 'renewal', 'extension', 'assignment', 'transfer'
        ],
        'low': [
            'whereas', 'hereinafter', 'party', 'parties', 'agreement',
            'contract', 'acknowledge', 'represent', 'recital'
        ]
    }
    
    def __init__(self, model_version: str = "rule-based-v1.0"):
        self.model_version = model_version
    
    def assess_clause(
        self,
        clause_text: str,
        clause_type: Optional[str] = None,
        document_context: Optional[Dict] = None
    ) -> Dict:
        """
        Assess risk for a single clause
        
        Args:
            clause_text: Text of the clause
            clause_type: Optional clause type (e.g., 'termination', 'payment')
            document_context: Optional context about the document
            
        Returns:
            {
                "risk_level": "high" | "medium" | "low",
                "risk_score": float (0-1),
                "risk_category": str,
                "confidence": float (0-1),
                "risk_factors": List[str],
                "explanation": str,
                "recommendation": str,
                "shap_values": dict (placeholder)
            }
        """
        clause_lower = clause_text.lower()
        
        # Count keyword matches by risk level
        high_matches = self._count_keyword_matches(clause_lower, self.RISK_KEYWORDS['high'])
        medium_matches = self._count_keyword_matches(clause_lower, self.RISK_KEYWORDS['medium'])
        low_matches = self._count_keyword_matches(clause_lower, self.RISK_KEYWORDS['low'])
        
        # Determine risk level and score
        risk_level, risk_score, risk_factors = self._calculate_risk(
            high_matches, medium_matches, low_matches, clause_type
        )
        
        # Determine risk category
        risk_category = self._categorize_risk(clause_text, clause_type, risk_factors)
        
        # Calculate confidence (placeholder - would be model confidence in real implementation)
        confidence = self._calculate_confidence(high_matches, medium_matches, low_matches)
        
        # Generate explanation and recommendation
        explanation = self._generate_explanation(risk_level, risk_factors, clause_type)
        recommendation = self._generate_recommendation(risk_level, risk_category)
        
        # Placeholder SHAP values (would be real SHAP analysis in ML implementation)
        shap_values = self._generate_shap_placeholder(clause_text, risk_factors)
        
        return {
            'risk_level': risk_level,
            'risk_score': risk_score,
            'risk_category': risk_category,
            'confidence': confidence,
            'risk_factors': risk_factors,
            'explanation': explanation,
            'recommendation': recommendation,
            'shap_values': shap_values,
            'model_version': self.model_version
        }
    
    def assess_document(
        self,
        clauses: List[Dict],
        document_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Assess risk for entire document
        
        Args:
            clauses: List of clause dicts with 'text' and optional 'type'
            document_metadata: Optional document metadata
            
        Returns:
            {
                "overall_risk_level": str,
                "overall_risk_score": float,
                "clause_assessments": List[Dict],
                "summary": Dict
            }
        """
        assessments = []
        
        for clause in clauses:
            assessment = self.assess_clause(
                clause_text=clause.get('text', ''),
                clause_type=clause.get('type'),
                document_context=document_metadata
            )
            assessment['clause_id'] = clause.get('id')
            assessments.append(assessment)
        
        # Calculate overall statistics
        high_count = sum(1 for a in assessments if a['risk_level'] == 'high')
        medium_count = sum(1 for a in assessments if a['risk_level'] == 'medium')
        low_count = sum(1 for a in assessments if a['risk_level'] == 'low')
        
        avg_score = sum(a['risk_score'] for a in assessments) / len(assessments) if assessments else 0
        
        # Determine overall risk level
        if high_count > len(assessments) * 0.3:
            overall_level = 'high'
        elif medium_count + high_count > len(assessments) * 0.5:
            overall_level = 'medium'
        else:
            overall_level = 'low'
        
        return {
            'overall_risk_level': overall_level,
            'overall_risk_score': avg_score,
            'clause_assessments': assessments,
            'summary': {
                'total_clauses': len(assessments),
                'high_risk_clauses': high_count,
                'medium_risk_clauses': medium_count,
                'low_risk_clauses': low_count,
                'average_risk_score': avg_score
            }
        }
    
    def _count_keyword_matches(self, text: str, keywords: List[str]) -> List[str]:
        """Count and return matched keywords"""
        matches = []
        for keyword in keywords:
            if keyword in text:
                matches.append(keyword)
        return matches
    
    def _calculate_risk(
        self,
        high_matches: List[str],
        medium_matches: List[str],
        low_matches: List[str],
        clause_type: Optional[str]
    ) -> Tuple[str, float, List[str]]:
        """Calculate risk level and score"""
        risk_factors = []
        
        # Weight the matches
        high_weight = len(high_matches) * 3
        medium_weight = len(medium_matches) * 2
        low_weight = len(low_matches) * 1
        
        total_weight = high_weight + medium_weight + low_weight
        
        # Add clause type specific risk
        type_boost = 0
        if clause_type:
            high_risk_types = ['termination', 'liability', 'indemnification', 'warranty']
            if clause_type.lower() in high_risk_types:
                type_boost = 10
                risk_factors.append(f"High-risk clause type: {clause_type}")
        
        total_weight += type_boost
        
        # Normalize to 0-1 score
        risk_score = min(total_weight / 20.0, 1.0)
        
        # Determine level
        if risk_score >= 0.7 or len(high_matches) >= 2:
            risk_level = 'high'
        elif risk_score >= 0.4 or len(high_matches) >= 1 or len(medium_matches) >= 3:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        # Build risk factors list
        if high_matches:
            risk_factors.extend([f"High-risk keyword: {kw}" for kw in high_matches[:3]])
        if medium_matches and risk_level != 'low':
            risk_factors.extend([f"Medium-risk keyword: {kw}" for kw in medium_matches[:2]])
        
        return risk_level, risk_score, risk_factors
    
    def _categorize_risk(
        self,
        clause_text: str,
        clause_type: Optional[str],
        risk_factors: List[str]
    ) -> str:
        """Categorize the type of risk"""
        clause_lower = clause_text.lower()
        
        if clause_type:
            return clause_type.lower()
        
        # Rule-based categorization
        if any(kw in clause_lower for kw in ['terminat', 'breach', 'default']):
            return 'termination_risk'
        elif any(kw in clause_lower for kw in ['liabilit', 'indemnif', 'damag']):
            return 'liability_risk'
        elif any(kw in clause_lower for kw in ['payment', 'fee', 'compensat']):
            return 'financial_risk'
        elif any(kw in clause_lower for kw in ['intellectual property', 'confidential']):
            return 'ip_risk'
        elif any(kw in clause_lower for kw in ['warrant', 'represent']):
            return 'warranty_risk'
        else:
            return 'general_risk'
    
    def _calculate_confidence(
        self,
        high_matches: List[str],
        medium_matches: List[str],
        low_matches: List[str]
    ) -> float:
        """Calculate confidence score (placeholder)"""
        total_matches = len(high_matches) + len(medium_matches) + len(low_matches)
        
        # More matches = higher confidence in rule-based system
        if total_matches >= 5:
            return 0.85
        elif total_matches >= 3:
            return 0.70
        elif total_matches >= 1:
            return 0.55
        else:
            return 0.40
    
    def _generate_explanation(
        self,
        risk_level: str,
        risk_factors: List[str],
        clause_type: Optional[str]
    ) -> str:
        """Generate human-readable explanation"""
        if risk_level == 'high':
            base = "This clause contains multiple high-risk elements that require careful review."
        elif risk_level == 'medium':
            base = "This clause has moderate risk factors that should be evaluated."
        else:
            base = "This clause appears to be standard with minimal risk."
        
        if risk_factors:
            factors_str = "; ".join(risk_factors[:3])
            return f"{base} Key factors: {factors_str}."
        
        return base
    
    def _generate_recommendation(self, risk_level: str, risk_category: str) -> str:
        """Generate actionable recommendation"""
        recommendations = {
            'high': "Recommend legal review before signing. Consider negotiating terms or seeking clarification.",
            'medium': "Review carefully and ensure terms are acceptable. May benefit from legal consultation.",
            'low': "Standard clause - proceed with normal review process."
        }
        
        base_rec = recommendations.get(risk_level, recommendations['low'])
        
        # Add category-specific recommendations
        category_recs = {
            'termination_risk': "Pay special attention to termination conditions and notice periods.",
            'liability_risk': "Verify liability caps and insurance requirements.",
            'financial_risk': "Confirm payment terms and conditions are acceptable.",
            'ip_risk': "Ensure intellectual property rights are clearly defined.",
            'warranty_risk': "Review warranty limitations and exclusions."
        }
        
        if risk_category in category_recs:
            return f"{base_rec} {category_recs[risk_category]}"
        
        return base_rec
    
    def _generate_shap_placeholder(
        self,
        clause_text: str,
        risk_factors: List[str]
    ) -> Dict:
        """
        Generate placeholder SHAP values
        In real ML implementation, this would be actual SHAP feature importance
        """
        words = clause_text.lower().split()[:50]  # First 50 words
        
        shap_values = {}
        for i, word in enumerate(words):
            # Assign higher values to risk keywords
            if any(kw in word for kw in ['terminat', 'liabilit', 'breach']):
                shap_values[f"word_{i}_{word}"] = 0.8
            elif any(kw in word for kw in ['payment', 'obligation', 'duty']):
                shap_values[f"word_{i}_{word}"] = 0.4
            else:
                shap_values[f"word_{i}_{word}"] = 0.1
        
        return {
            'feature_importance': shap_values,
            'model_type': 'rule_based_placeholder',
            'note': 'Replace with actual SHAP values when ML model is integrated'
        }


# Global instance
_risk_assessor = None


def get_risk_assessor() -> RiskAssessor:
    """Get or create global risk assessor instance"""
    global _risk_assessor
    if _risk_assessor is None:
        _risk_assessor = RiskAssessor()
    return _risk_assessor
