"""
Medicine Resolution Service
Maps NLU-extracted medicine text to database medicine using fuzzy matching
"""

import re
import logging
from typing import Optional, List, Tuple
from rapidfuzz import fuzz
from app.models import Medicine
from app.config import db

# Configure logging
logger = logging.getLogger(__name__)

class MedicineResolver:
    """Resolves medicine entity text to database medicine record"""
    
    CONFIDENCE_THRESHOLD = 0.85
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """
        Normalize text for comparison
        - Convert to lowercase
        - Remove extra spaces
        - Remove special characters except numbers
        """
        if not text:
            return ""
        
        # Lowercase
        text = text.lower()
        
        # Remove special characters except spaces and numbers
        text = re.sub(r'[^a-z0-9\s]', '', text)
        
        # Remove extra spaces
        text = ' '.join(text.split())
        
        return text
    
    @staticmethod
    def extract_numeric_strength(text: str) -> Optional[int]:
        """Extract numeric strength from medicine name (e.g., 500 from 'Paracetamol 500')"""
        numbers = re.findall(r'\d+', text)
        if numbers:
            return int(numbers[0])
        return None
    
    @staticmethod
    def get_candidates(entity_text: str) -> List[Medicine]:
        """
        Fetch candidate medicines using partial string match
        Returns medicines that partially match the normalized entity text
        """
        normalized_input = MedicineResolver.normalize_text(entity_text)
        
        if not normalized_input:
            return []
        
        # Use LIKE for partial matching
        # Search in normalized lowercase names
        candidates = Medicine.query.filter(
            db.func.lower(Medicine.name).like(f'%{normalized_input}%')
        ).all()
        
        return candidates
    
    @staticmethod
    def compute_similarity(text1: str, text2: str) -> float:
        """
        Compute similarity score between two texts
        Uses token sort ratio for better matching with reordered words
        Returns score between 0 and 1
        """
        normalized1 = MedicineResolver.normalize_text(text1)
        normalized2 = MedicineResolver.normalize_text(text2)
        
        # Use token sort ratio (good for partial matches and word order differences)
        score = fuzz.token_sort_ratio(normalized1, normalized2) / 100.0
        
        return score
    
    @staticmethod
    def resolve(entity_text: str) -> Optional[Medicine]:
        """
        Resolve medicine entity text to a database medicine record
        
        Args:
            entity_text: Medicine name extracted from NLU
            
        Returns:
            Medicine record or None if no confident match found
        """
        if not entity_text:
            return None
        
        # Get candidate medicines
        candidates = MedicineResolver.get_candidates(entity_text)
        
        if not candidates:
            return None
        
        # Compute similarity scores for each candidate
        scored_candidates = []
        for candidate in candidates:
            score = MedicineResolver.compute_similarity(entity_text, candidate.name)
            scored_candidates.append((candidate, score))
        
        # Sort by score (descending)
        scored_candidates.sort(key=lambda x: x[1], reverse=True)
        
        # Get the best match
        best_candidate, best_score = scored_candidates[0]
        
        # Check if score meets threshold
        if best_score < MedicineResolver.CONFIDENCE_THRESHOLD:
            return None
        
        # Handle ties (candidates with same or very close scores)
        tied_candidates = [
            (cand, score) for cand, score in scored_candidates
            if abs(score - best_score) < 0.01  # Within 1% of best score
        ]
        
        if len(tied_candidates) > 1:
            # Apply tie-breaker: prefer lower numeric strength, then lower ID
            def tie_breaker_key(item):
                candidate, _ = item
                strength = MedicineResolver.extract_numeric_strength(candidate.name)
                # Return tuple: (strength or infinity, id)
                # Lower values come first
                return (strength if strength is not None else float('inf'), candidate.id)
            
            tied_candidates.sort(key=tie_breaker_key)
            best_candidate = tied_candidates[0][0]
        
        return best_candidate
    
    @staticmethod
    def resolve_with_confidence(entity_text: str) -> Tuple[Optional[Medicine], float]:
        """
        Resolve medicine and return confidence score
        
        Returns:
            Tuple of (Medicine or None, confidence_score)
        """
        if not entity_text:
            return None, 0.0
        
        candidates = MedicineResolver.get_candidates(entity_text)
        
        if not candidates:
            return None, 0.0
        
        scored_candidates = [
            (candidate, MedicineResolver.compute_similarity(entity_text, candidate.name))
            for candidate in candidates
        ]
        
        if not scored_candidates:
            return None, 0.0
        
        scored_candidates.sort(key=lambda x: x[1], reverse=True)
        best_candidate, best_score = scored_candidates[0]
        
        if best_score < MedicineResolver.CONFIDENCE_THRESHOLD:
            return None, best_score
        
        # Apply tie-breaker if needed
        tied_candidates = [
            (cand, score) for cand, score in scored_candidates
            if abs(score - best_score) < 0.01
        ]
        
        if len(tied_candidates) > 1:
            def tie_breaker_key(item):
                candidate, _ = item
                strength = MedicineResolver.extract_numeric_strength(candidate.name)
                return (strength if strength is not None else float('inf'), candidate.id)
            
            tied_candidates.sort(key=tie_breaker_key)
            best_candidate = tied_candidates[0][0]
        
        return best_candidate, best_score