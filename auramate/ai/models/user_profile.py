from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class UserProfile:
    # Cilt Özellikleri
    skin_type: str              # 'oily' | 'dry' | 'combination' | 'normal' | 'sensitive'
    skin_concerns: List[str] = field(default_factory=list)    # ['acne', 'hyperpigmentation', 'aging', 'dehydration']
    skin_tone: str = 'medium'  # 'fair' | 'medium' | 'olive' | 'deep'

    # Saç Özellikleri
    hair_type: str = 'unknown'  # '1a-straight' | '2c-wavy' | '3b-curly' | '4c-coily'
    hair_concerns: List[str] = field(default_factory=list)    # ['frizz', 'damage', 'oily_scalp', 'hair_loss']

    # Güvenlik & Alerjenler
    allergens: List[str] = field(default_factory=list)        # ['fragrance', 'parabens', 'alcohol', 'nuts']
    avoid_ingredients: List[str] = field(default_factory=list)
    prefer_vegan: bool = False
    prefer_cruelty_free: bool = False
    eco_friendly: bool = False
    gluten_free: bool = False

    # Bütçe (Sayısal Arılık)
    budget_min: int = 0
    budget_max: int = 5000


# INCI eşdeğerleri ve risk seviyeleri
ALLERGEN_MAP: dict[str, list[str]] = {
    "fragrance":   ["Parfum", "Linalool", "Limonene", "Citronellol", "Geraniol"],
    "parabens":    ["Methylparaben", "Propylparaben", "Butylparaben", "Ethylparaben"],
    "sulfates":    ["Sodium Lauryl Sulfate", "Sodium Laureth Sulfate", "Ammonium Lauryl Sulfate"],
    "silicones":   ["Dimethicone", "Cyclopentasiloxane", "Cyclomethicone"],
    "alcohol":     ["Alcohol Denat", "Isopropyl Alcohol", "Ethanol"],
    "nuts":        ["Prunus Amygdalus Dulcis Oil", "Arachis Hypogaea Oil", "Macadamia Ternifolia"],
    "gluten":      ["Triticum Vulgare", "Hydrolyzed Wheat Protein", "Hordeum Vulgare"],
}

ALLERGEN_RISK: dict[str, str] = {
    "fragrance": "HIGH",
    "parabens":  "MEDIUM",
    "sulfates":  "HIGH",
    "silicones": "LOW",
    "alcohol":   "MEDIUM",
    "nuts":      "HIGH",
    "gluten":    "MEDIUM",
}

# Cilt tipine göre faydalı bileşenler
SKIN_HEROES: dict[str, list[str]] = {
    "oily":        ["niacinamide", "salicylic acid", "zinc", "clay", "tea tree"],
    "dry":         ["hyaluronic acid", "ceramide", "glycerin", "squalane", "shea butter"],
    "combination": ["niacinamide", "hyaluronic acid", "peptides", "aloe vera"],
    "sensitive":   ["centella asiatica", "allantoin", "bisabolol", "oat extract"],
    "normal":      ["vitamin c", "retinol", "peptides", "antioxidants"],
}
