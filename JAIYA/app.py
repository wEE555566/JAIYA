import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
import numpy as np
import logging
from typing import Dict, List, Optional, Union, Tuple
import os

logger = logging.getLogger(__name__)

class MedicationCLIPModel:
    """
    This class implements a medication detection model using CLIP (Contrastive Language-Image Pre-training).
    CLIP is powerful because it can be prompted with natural language to detect objects in images.
    """
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Using device: {self.device}")
        
        # In production, you would load pre-trained models:
        # self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
        
        # For this example, we'll simulate the model
        self.transform = transforms.Compose([
            transforms.Resize(224),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize((0.48145466, 0.4578275, 0.40821073), 
                                 (0.26862954, 0.26130258, 0.27577711))
        ])
        
        # Medication types that the model can recognize
        self.medication_types = [
            "ยาพาราเซตามอล", 
            "ยาแอสไพริน",
            "ยาเม็ดสีขาว", 
            "ยาเม็ดสีส้ม",
            "ยาแคปซูลสีแดง-ขาว",
            "ยาแคปซูลสีเขียว"
        ]
        
        # Text prompts for detecting if medication has been taken
        self.status_prompts = [
            "ภาพมือถือยา",
            "ยาอยู่ในมือ",
            "กำลังกินยา",
            "กำลังจะกินยา",
            "ยาในบรรจุภัณฑ์", 
            "ยาในแผง"
        ]
        
        logger.info("Medication detection model initialized")
    
    def preprocess_image(self, image: Image.Image) -> torch.Tensor:
        """Preprocess image for model input"""
        return self.transform(image).unsqueeze(0).to(self.device)
    
    def _simulate_text_image_similarity(self, image_features: torch.Tensor, text_features: torch.Tensor) -> torch.Tensor:
        """Simulate cosine similarity between image and text features"""
        # In a real implementation this would be:
        # return (image_features @ text_features.T).softmax(dim=-1)
        
        # For simulation, we'll return random values
        import random
        similarities = [random.uniform(0.1, 0.9) for _ in range(len(text_features))]
        return torch.tensor(similarities)
    
    def _encode_image(self, image: torch.Tensor) -> torch.Tensor:
        """Encode image to feature vector (simulated)"""
        # In a real implementation this would be:
        # with torch.no_grad():
        #     return self.model.encode_image(image)
        
        # For simulation, just return a random vector
        return torch.randn(1, 512)
    
    def _encode_text(self, text_prompts: List[str]) -> torch.Tensor:
        """Encode text prompts to feature vectors (simulated)"""
        # In a real implementation this would be:
        # text = clip.tokenize(text_prompts).to(self.device)
        # with torch.no_grad():
        #     return self.model.encode_text(text)
        
        # For simulation, just return random vectors
        return torch.randn(len(text_prompts), 512)
    
    def detect_medication_type(self, image: Image.Image) -> Tuple[Optional[str], float]:
        """Detect which medication is in the image"""
        try:
            # Preprocess the image
            image_tensor = self.preprocess_image(image)
            
            # Generate text prompts for medication detection
            med_prompts = [f"ภาพของ{med_type}" for med_type in self.medication_types]
            
            # In a real implementation, encode image and text
            image_features = self._encode_image(image_tensor)
            text_features = self._encode_text(med_prompts)
            
            # Get similarities
            similarities = self._simulate_text_image_similarity(image_features, text_features)
            
            # Find the most similar medication
            max_idx = similarities.argmax().item()
            confidence = similarities[max_idx].item()
            
            # Only return a medication if confidence is high enough
            if confidence > 0.5:
                return self.medication_types[max_idx], confidence
            else:
                return None, confidence
                
        except Exception as e:
            logger.error(f"Error in medication type detection: {str(e)}")
            return None, 0.0
    
    def detect_medication_status(self, image: Image.Image) -> Tuple[str, float]:
        """Detect if the person has taken the medication or is about to take it"""
        try:
            # Preprocess the image
            image_tensor = self.preprocess_image(image)
            
            # Generate text prompts for status detection
            consumed_prompts = ["ภาพคนกำลังกินยา", "ภาพยาในปาก", "ภาพกำลังกลืนยา"]
            unopened_prompts = ["ภาพยาในแผง", "ภาพยาในขวด", "ภาพยาในกล่อง"]
            
            # Combine all status prompts
            all_prompts = consumed_prompts + unopened_prompts
            
            # In a real implementation, encode image and text
            image_features = self._encode_image(image_tensor)
            text_features = self._encode_text(all_prompts)
            
            # Get similarities
            similarities = self._simulate_text_image_similarity(image_features, text_features)
            
            # Calculate average similarity for each category
            consumed_sim = similarities[:len(consumed_prompts)].mean().item()
            unopened_sim = similarities[len(consumed_prompts):].mean().item()
            
            # Determine status based on similarity scores
            if consumed_sim > unopened_sim:
                return "กินยาแล้ว", consumed_sim
            else:
                return "ยังไม่ได้กินยา", unopened_sim
                
        except Exception as e:
            logger.error(f"Error in medication status detection: {str(e)}")
            return "ไม่สามารถระบุสถานะได้", 0.0
    
    def detect(self, image: Image.Image) -> Dict[str, Union[bool, str, float]]:
        """
        Main detection method that combines medication type and status detection
        
        Args:
            image: PIL Image object
            
        Returns:
            dict: Detection results with keys:
                - medication_detected: bool
                - medication_type: Optional[str]
                - confidence: float
                - status: str
        """
        # For simulation purposes, let's add some randomness
        import random
        
        # Sometimes randomly fail to detect any medication (10% chance)
        if random.random() < 0.1:
            return {
                "medication_detected": False,
                "medication_type": None,
                "confidence": random.uniform(0.1, 0.3),
                "status": "ไม่พบยา"
            }
        
        # Detect medication type
        medication_type, confidence = self.detect_medication_type(image)
        
        # If no medication detected, return negative result
        if medication_type is None:
            return {
                "medication_detected": False,
                "medication_type": None,
                "confidence": confidence,
                "status": "ไม่พบยา"
            }
        
        # Detect if the medication has been taken
        status, status_confidence = self.detect_medication_status(image)
        
        # Return the combined result
        return {
            "medication_detected": True,
            "medication_type": medication_type,
            "confidence": confidence,
            "status": status
        }

# Usage example
if __name__ == "__main__":
    # Create model instance
    model = MedicationCLIPModel()
    
    # Test with a sample image
    test_image = Image.new('RGB', (640, 480), color='white')
    result = model.detect(test_image)
    print(result)