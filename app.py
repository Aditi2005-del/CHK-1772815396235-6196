from flask import Flask, render_template, request, jsonify, session, send_file, make_response
import pandas as pd
import numpy as np
import pickle
import random
import json
import os
from datetime import datetime
from fpdf import FPDF
import io

app = Flask(__name__)
app.secret_key = 'health_ai_secret_key_2024_12345'

# Ensure directories exist
os.makedirs('templates', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)
os.makedirs('models', exist_ok=True)
os.makedirs('data', exist_ok=True)

# ==================== EXPANDED SYMPTOM DATABASE WITH 15+ DISEASES ====================
symptom_database = {
    "Common Cold": {
        "symptoms": ["cough", "sneezing", "runny nose", "sore throat", "mild fever", "fatigue", "headache", "congestion"],
        "tips": [
            "Get plenty of rest and sleep (7-8 hours)",
            "Stay hydrated with warm fluids like herbal tea",
            "Use a humidifier to ease congestion",
            "Gargle with warm salt water for sore throat",
            "Avoid smoking and secondhand smoke",
            "Wash hands frequently to prevent spread"
        ],
        "diet": [
            "Warm chicken soup - helps reduce inflammation",
            "Honey with warm water - soothes throat",
            "Ginger tea - boosts immunity",
            "Citrus fruits (oranges, lemons) - vitamin C",
            "Garlic - natural antibiotic properties",
            "Warm turmeric milk - anti-inflammatory"
        ],
        "medicines": [
            {"name": "Paracetamol (500mg)", "link": "https://www.1mg.com/drugs/paracetamol-391", "price": "₹30"},
            {"name": "Cetirizine (10mg)", "link": "https://www.1mg.com/drugs/cetirizine-105", "price": "₹25"},
            {"name": "Vitamin C tablets", "link": "https://www.1mg.com/drugs/vitamin-c-1201", "price": "₹150"},
            {"name": "Nasal spray", "link": "https://www.1mg.com/drugs/oxymetazoline-5402", "price": "₹85"}
        ]
    },
    "Influenza (Flu)": {
        "symptoms": ["high fever", "body aches", "fatigue", "dry cough", "headache", "chills", "loss of appetite", "weakness"],
        "tips": [
            "Complete bed rest for 3-5 days",
            "Isolate to prevent spreading to others",
            "Take lukewarm baths to reduce fever",
            "Use blankets during chills",
            "Monitor temperature every 4 hours",
            "Get annual flu vaccination"
        ],
        "diet": [
            "Protein-rich foods for recovery (eggs, lean meat)",
            "Warm oatmeal with honey for energy",
            "Vegetable broths and soups for hydration",
            "Bananas for potassium and easy digestion",
            "Herbal teas with turmeric and ginger",
            "Coconut water for electrolytes"
        ],
        "medicines": [
            {"name": "Oseltamivir (Tamiflu)", "link": "https://www.1mg.com/drugs/oseltamivir-10592", "price": "₹450"},
            {"name": "Ibuprofen (400mg)", "link": "https://www.1mg.com/drugs/ibuprofen-392", "price": "₹35"},
            {"name": "Cough syrup", "link": "https://www.1mg.com/drugs/ascoril-3601", "price": "₹95"},
            {"name": "Multivitamin tablets", "link": "https://www.1mg.com/drugs/supradyn-6723", "price": "₹220"}
        ]
    },
    "Hypertension": {
        "symptoms": ["headache", "dizziness", "blurred vision", "chest pain", "shortness of breath", "nosebleeds", "anxiety", "palpitations"],
        "tips": [
            "Monitor blood pressure daily at same time",
            "Reduce sodium intake to less than 1500mg/day",
            "Practice deep breathing exercises for 10 minutes daily",
            "Walk for 30 minutes at least 5 days a week",
            "Avoid caffeine and alcohol completely",
            "Maintain healthy weight and stress levels",
            "Quit smoking if applicable"
        ],
        "diet": [
            "DASH diet - plenty of fruits and vegetables",
            "Low-fat dairy products like yogurt",
            "Whole grains like oats, quinoa, brown rice",
            "Potassium-rich foods (bananas, sweet potatoes)",
            "Leafy greens like spinach and kale",
            "Beans and legumes for fiber",
            "Nuts and seeds in moderation"
        ],
        "medicines": [
            {"name": "Amlodipine (5mg)", "link": "https://www.1mg.com/drugs/amlodipine-99", "price": "₹45"},
            {"name": "Losartan (50mg)", "link": "https://www.1mg.com/drugs/losartan-1008", "price": "₹65"},
            {"name": "Metoprolol (25mg)", "link": "https://www.1mg.com/drugs/metoprolol-1041", "price": "₹55"},
            {"name": "Hydrochlorothiazide", "link": "https://www.1mg.com/drugs/hydrochlorothiazide-867", "price": "₹40"}
        ]
    },
    "Type 2 Diabetes": {
        "symptoms": ["frequent urination", "excessive thirst", "fatigue", "blurred vision", "slow healing", "tingling feet", "hunger", "weight loss"],
        "tips": [
            "Monitor blood sugar at least 4 times daily",
            "Exercise after meals to lower glucose levels",
            "Check feet daily for cuts or wounds",
            "Take medications exactly as prescribed",
            "Stay hydrated with water only",
            "Regular eye and kidney checkups",
            "Wear medical ID bracelet"
        ],
        "diet": [
            "Low glycemic index foods (whole grains)",
            "High fiber vegetables (broccoli, spinach)",
            "Lean proteins like chicken and fish",
            "Healthy fats from nuts and avocados",
            "Avoid sugary drinks and processed foods",
            "Eat small, frequent meals",
            "Include cinnamon in diet"
        ],
        "medicines": [
            {"name": "Metformin (500mg)", "link": "https://www.1mg.com/drugs/metformin-1049", "price": "₹35"},
            {"name": "Glimepiride (1mg)", "link": "https://www.1mg.com/drugs/glimepiride-709", "price": "₹50"},
            {"name": "Insulin pen", "link": "https://www.1mg.com/drugs/insulin-928", "price": "₹650"},
            {"name": "Glucometer", "link": "https://www.1mg.com/drugs/glucometer-5401", "price": "₹1200"}
        ]
    },
    "Migraine": {
        "symptoms": ["severe headache", "nausea", "light sensitivity", "sound sensitivity", "vomiting", "visual aura", "throbbing pain", "dizziness"],
        "tips": [
            "Rest in a dark, quiet room during attacks",
            "Apply cold compress to forehead and neck",
            "Identify and avoid trigger foods",
            "Maintain regular sleep schedule (7-8 hours)",
            "Practice relaxation techniques like meditation",
            "Keep a headache diary to track patterns",
            "Avoid skipping meals"
        ],
        "diet": [
            "Magnesium-rich foods (spinach, almonds)",
            "Avoid aged cheeses and processed meats",
            "Regular meals to prevent hunger triggers",
            "Caffeine in moderation (green tea)",
            "Stay hydrated with water throughout day",
            "Foods rich in omega-3 (salmon, walnuts)",
            "Fresh fruits and vegetables"
        ],
        "medicines": [
            {"name": "Sumatriptan (50mg)", "link": "https://www.1mg.com/drugs/sumatriptan-1672", "price": "₹180"},
            {"name": "Naproxen (250mg)", "link": "https://www.1mg.com/drugs/naproxen-1175", "price": "₹65"},
            {"name": "Propranolol (40mg)", "link": "https://www.1mg.com/drugs/propranolol-1376", "price": "₹45"},
            {"name": "Anti-nausea tablets", "link": "https://www.1mg.com/drugs/ondansetron-1189", "price": "₹55"}
        ]
    },
    "Asthma": {
        "symptoms": ["wheezing", "shortness of breath", "chest tightness", "coughing", "difficulty breathing", "rapid breathing", "anxiety", "fatigue"],
        "tips": [
            "Use inhaler exactly as prescribed",
            "Identify and avoid known triggers (dust, pollen)",
            "Practice breathing exercises daily",
            "Keep rescue inhaler with you always",
            "Monitor peak flow readings daily",
            "Get annual flu vaccine",
            "Keep home clean and dust-free"
        ],
        "diet": [
            "Anti-inflammatory foods (berries, fish)",
            "Vitamin D rich foods (eggs, fortified milk)",
            "Magnesium-rich nuts and seeds",
            "Avoid sulfites in wine and dried fruits",
            "Fresh fruits and vegetables",
            "Warm fluids to soothe airways",
            "Ginger and turmeric for inflammation"
        ],
        "medicines": [
            {"name": "Salbutamol inhaler", "link": "https://www.1mg.com/drugs/salbutamol-1494", "price": "₹180"},
            {"name": "Budesonide inhaler", "link": "https://www.1mg.com/drugs/budesonide-428", "price": "₹320"},
            {"name": "Montelukast (10mg)", "link": "https://www.1mg.com/drugs/montelukast-1089", "price": "₹95"},
            {"name": "Peak flow meter", "link": "https://www.1mg.com/drugs/peak-flow-meter-5403", "price": "₹450"}
        ]
    },
    "Arthritis": {
        "symptoms": ["joint pain", "stiffness", "swelling", "reduced motion", "warm joints", "fatigue", "morning stiffness", "joint deformity"],
        "tips": [
            "Gentle exercise like swimming or walking",
            "Apply heat packs for stiffness, cold for swelling",
            "Use assistive devices to reduce joint stress",
            "Maintain healthy weight to reduce joint pressure",
            "Rest affected joints when painful",
            "Physical therapy exercises",
            "Avoid repetitive movements"
        ],
        "diet": [
            "Omega-3 fatty acids (salmon, sardines)",
            "Anti-inflammatory spices (turmeric, ginger)",
            "Calcium-rich foods (milk, yogurt)",
            "Vitamin D supplements or sunlight",
            "Colorful fruits and vegetables",
            "Avoid processed and fried foods",
            "Green tea for antioxidants"
        ],
        "medicines": [
            {"name": "Ibuprofen gel", "link": "https://www.1mg.com/drugs/ibuprofen-gel-393", "price": "₹85"},
            {"name": "Glucosamine", "link": "https://www.1mg.com/drugs/glucosamine-724", "price": "₹450"},
            {"name": "Methylprednisolone", "link": "https://www.1mg.com/drugs/methylprednisolone-1055", "price": "₹120"},
            {"name": "Hot/cold pack", "link": "https://www.1mg.com/drugs/hot-cold-pack-5404", "price": "₹299"}
        ]
    },
    "Gastroenteritis": {
        "symptoms": ["diarrhea", "vomiting", "nausea", "stomach pain", "fever", "dehydration", "loss of appetite", "cramping"],
        "tips": [
            "Rest your digestive system completely",
            "Stay hydrated with ORS solution",
            "Eat bland foods only when ready",
            "Wash hands frequently with soap",
            "Avoid dairy products temporarily",
            "Gradually reintroduce normal foods",
            "Monitor for signs of dehydration"
        ],
        "diet": [
            "BRAT diet (Bananas, Rice, Applesauce, Toast)",
            "Clear broths and vegetable soups",
            "Oral rehydration solution frequently",
            "Ginger tea for nausea relief",
            "Probiotic yogurt after recovery",
            "Avoid spicy and oily foods",
            "Crackers and plain biscuits"
        ],
        "medicines": [
            {"name": "ORS packets", "link": "https://www.1mg.com/drugs/ors-1203", "price": "₹25"},
            {"name": "Loperamide", "link": "https://www.1mg.com/drugs/loperamide-993", "price": "₹40"},
            {"name": "Zinc supplements", "link": "https://www.1mg.com/drugs/zinc-1872", "price": "₹90"},
            {"name": "Probiotics", "link": "https://www.1mg.com/drugs/probiotics-1380", "price": "₹220"}
        ]
    },
    "Anemia": {
        "symptoms": ["fatigue", "weakness", "pale skin", "shortness of breath", "dizziness", "cold hands", "headache", "irregular heartbeat"],
        "tips": [
            "Take iron supplements with vitamin C for absorption",
            "Eat iron-rich foods regularly",
            "Avoid tea or coffee with meals (blocks iron)",
            "Get enough sleep (7-8 hours)",
            "Gentle exercise to improve circulation",
            "Regular blood tests to monitor levels",
            "Cook in iron cookware if possible"
        ],
        "diet": [
            "Leafy green vegetables (spinach, kale)",
            "Lean red meat in moderation",
            "Beans and lentils (dal, chickpeas)",
            "Iron-fortified cereals and grains",
            "Citrus fruits for vitamin C",
            "Dried fruits (raisins, apricots)",
            "Nuts and seeds (pumpkin seeds)"
        ],
        "medicines": [
            {"name": "Ferrous sulfate", "link": "https://www.1mg.com/drugs/ferrous-sulfate-621", "price": "₹45"},
            {"name": "Folic acid", "link": "https://www.1mg.com/drugs/folic-acid-650", "price": "₹35"},
            {"name": "Vitamin B12", "link": "https://www.1mg.com/drugs/vitamin-b12-1781", "price": "₹120"},
            {"name": "Iron cookware", "link": "https://www.amazon.com/iron-cookware", "price": "₹1500"}
        ]
    },
    "Thyroid Disorder": {
        "symptoms": ["weight changes", "fatigue", "temperature sensitivity", "mood changes", "hair changes", "heart rate changes", "sleep issues", "dry skin"],
        "tips": [
            "Take medication at same time daily on empty stomach",
            "Avoid calcium/iron supplements within 4 hours of meds",
            "Manage stress through yoga or meditation",
            "Regular thyroid function tests every 3-6 months",
            "Monitor symptoms and report changes",
            "Get adequate sleep (7-8 hours)",
            "Exercise regularly but moderately"
        ],
        "diet": [
            "Selenium-rich Brazil nuts (2-3 daily)",
            "Zinc-rich foods (oysters, beef)",
            "Avoid excess soy products",
            "Iodized salt in moderation only",
            "High fiber foods for digestion",
            "Antioxidant-rich berries",
            "Lean proteins for energy"
        ],
        "medicines": [
            {"name": "Levothyroxine", "link": "https://www.1mg.com/drugs/levothyroxine-979", "price": "₹65"},
            {"name": "Methimazole", "link": "https://www.1mg.com/drugs/methimazole-1053", "price": "₹95"},
            {"name": "Selenium supplements", "link": "https://www.1mg.com/drugs/selenium-1519", "price": "₹280"},
            {"name": "Thyroid test kit", "link": "https://www.1mg.com/drugs/thyroid-test-5405", "price": "₹499"}
        ]
    },
    "Urinary Tract Infection": {
        "symptoms": ["burning urination", "frequent urination", "cloudy urine", "pelvic pain", "blood in urine", "fever", "urgency", "strong odor"],
        "tips": [
            "Drink plenty of water (8-10 glasses daily)",
            "Urinate frequently, don't hold it in",
            "Wipe from front to back after toilet",
            "Avoid irritating products (spermicides)",
            "Cranberry supplements may help prevent",
            "Empty bladder before and after intercourse",
            "Wear cotton underwear"
        ],
        "diet": [
            "Cranberry juice (unsweetened)",
            "Vitamin C rich foods (oranges, kiwi)",
            "Probiotic yogurt for good bacteria",
            "Water with lemon throughout day",
            "Avoid caffeine and alcohol",
            "Garlic for antimicrobial properties",
            "Fresh vegetables and fruits"
        ],
        "medicines": [
            {"name": "Nitrofurantoin", "link": "https://www.1mg.com/drugs/nitrofurantoin-1155", "price": "₹120"},
            {"name": "Ciprofloxacin", "link": "https://www.1mg.com/drugs/ciprofloxacin-487", "price": "₹95"},
            {"name": "Urinary analgesic", "link": "https://www.1mg.com/drugs/phenazopyridine-1275", "price": "₹75"},
            {"name": "Cranberry capsules", "link": "https://www.1mg.com/drugs/cranberry-5406", "price": "₹350"}
        ]
    },
    "Acid Reflux": {
        "symptoms": ["heartburn", "chest pain", "regurgitation", "difficulty swallowing", "chronic cough", "hoarseness", "nausea", "burping"],
        "tips": [
            "Eat small, frequent meals instead of large ones",
            "Don't lie down for 3 hours after eating",
            "Elevate head of bed by 6-8 inches",
            "Avoid tight clothing around waist",
            "Lose weight if overweight",
            "Quit smoking and limit alcohol",
            "Chew food thoroughly and eat slowly"
        ],
        "diet": [
            "Avoid spicy and fatty foods",
            "Limit citrus fruits and tomatoes",
            "Avoid peppermint and chocolate",
            "Choose lean proteins (chicken, fish)",
            "Eat non-citrus fruits (bananas, melons)",
            "Whole grains like oatmeal",
            "Ginger tea for soothing",
            "Alkaline water"
        ],
        "medicines": [
            {"name": "Omeprazole (20mg)", "link": "https://www.1mg.com/drugs/omeprazole-1187", "price": "₹45"},
            {"name": "Ranitidine (150mg)", "link": "https://www.1mg.com/drugs/ranitidine-1420", "price": "₹30"},
            {"name": "Antacid syrup", "link": "https://www.1mg.com/drugs/antacid-5407", "price": "₹55"},
            {"name": "Gaviscon", "link": "https://www.1mg.com/drugs/gaviscon-5408", "price": "₹95"}
        ]
    },
    "Allergic Rhinitis": {
        "symptoms": ["sneezing", "runny nose", "itchy eyes", "nasal congestion", "watery eyes", "itchy throat", "fatigue", "headache"],
        "tips": [
            "Avoid known allergens (pollen, dust, pet dander)",
            "Use air purifier at home",
            "Keep windows closed during high pollen",
            "Wash bedding in hot water weekly",
            "Shower after being outdoors",
            "Wear mask during cleaning",
            "Use saline nasal rinse daily"
        ],
        "diet": [
            "Anti-inflammatory foods (salmon, walnuts)",
            "Local honey may help build tolerance",
            "Vitamin C rich foods",
            "Quercetin-rich foods (onions, apples)",
            "Probiotic foods for immunity",
            "Stay hydrated with water",
            "Avoid foods you're allergic to"
        ],
        "medicines": [
            {"name": "Cetirizine (10mg)", "link": "https://www.1mg.com/drugs/cetirizine-105", "price": "₹25"},
            {"name": "Levocetirizine", "link": "https://www.1mg.com/drugs/levocetirizine-976", "price": "₹45"},
            {"name": "Nasal spray", "link": "https://www.1mg.com/drugs/fluticasone-5409", "price": "₹220"},
            {"name": "Eye drops", "link": "https://www.1mg.com/drugs/olopatadine-5410", "price": "₹150"}
        ]
    },
    "Bronchitis": {
        "symptoms": ["persistent cough", "mucus production", "fatigue", "shortness of breath", "chest discomfort", "fever", "chills", "wheezing"],
        "tips": [
            "Get plenty of rest to recover",
            "Use humidifier to loosen mucus",
            "Drink warm fluids throughout day",
            "Avoid smoke and lung irritants",
            "Practice deep breathing exercises",
            "Elevate head while sleeping",
            "Get vaccinated against flu and pneumonia"
        ],
        "diet": [
            "Warm soups and broths",
            "Honey in warm water or tea",
            "Ginger and turmeric tea",
            "Garlic for antimicrobial effects",
            "Vitamin C rich fruits",
            "Protein-rich foods for healing",
            "Avoid dairy if it thickens mucus"
        ],
        "medicines": [
            {"name": "Amoxicillin", "link": "https://www.1mg.com/drugs/amoxicillin-89", "price": "₹65"},
            {"name": "Cough expectorant", "link": "https://www.1mg.com/drugs/ambroxol-5411", "price": "₹45"},
            {"name": "Inhaler if needed", "link": "https://www.1mg.com/drugs/albuterol-5412", "price": "₹180"},
            {"name": "Steam vaporizer", "link": "https://www.amazon.com/vaporizer", "price": "₹1200"}
        ]
    },
    "Pneumonia": {
        "symptoms": ["high fever", "productive cough", "chest pain", "shortness of breath", "fatigue", "chills", "nausea", "confusion in elderly"],
        "tips": [
            "Seek immediate medical attention",
            "Complete full course of antibiotics",
            "Get plenty of bed rest",
            "Use cool-mist humidifier",
            "Practice breathing exercises",
            "Avoid smoking and secondhand smoke",
            "Get pneumococcal vaccine after recovery"
        ],
        "diet": [
            "High protein foods for recovery",
            "Warm soups and broths",
            "Vitamin C rich fruits",
            "Zinc-rich foods (nuts, seeds)",
            "Stay hydrated with water",
            "Soft, easy-to-eat foods",
            "Avoid dairy if it increases mucus"
        ],
        "medicines": [
            {"name": "Azithromycin", "link": "https://www.1mg.com/drugs/azithromycin-201", "price": "₹120"},
            {"name": "Levofloxacin", "link": "https://www.1mg.com/drugs/levofloxacin-977", "price": "₹150"},
            {"name": "Cough syrup", "link": "https://www.1mg.com/drugs/cough-syrup-5413", "price": "₹85"},
            {"name": "Pulse oximeter", "link": "https://www.1mg.com/drugs/pulse-oximeter-5414", "price": "₹1800"}
        ]
    }
}

# Save database to file
with open('models/symptom_database.json', 'w') as f:
    json.dump(symptom_database, f, indent=2)

# ==================== CHATBOT RESPONSES ====================
chatbot_responses = {
    "What are the symptoms of diabetes?": "Common symptoms include frequent urination, excessive thirst, unexplained weight loss, fatigue, blurred vision, and slow-healing wounds. Type 1 and Type 2 diabetes share many symptoms but Type 2 often develops gradually. If you experience these symptoms, please consult a doctor for proper testing.",
    
    "How can I lower my blood pressure naturally?": "Here are natural ways to lower blood pressure:\n\n1. Reduce sodium intake to less than 1500mg/day\n2. Exercise 30 minutes daily (walking, swimming)\n3. Maintain healthy weight\n4. Limit alcohol consumption\n5. Manage stress through meditation\n6. Quit smoking\n7. Get adequate sleep (7-8 hours)\n8. Eat potassium-rich foods (bananas, sweet potatoes)\n\nAlways monitor your BP regularly and consult your doctor.",
    
    "What foods are good for heart health?": "Heart-healthy foods include:\n\n• Oily fish (salmon, mackerel, sardines) - omega-3 fatty acids\n• Nuts (walnuts, almonds) - healthy fats\n• Berries - antioxidants\n• Oats and whole grains - fiber\n• Dark leafy greens - vitamins\n• Avocados - healthy monounsaturated fats\n• Olive oil - anti-inflammatory\n• Legumes - plant protein\n\nLimit saturated fats, trans fats, and processed foods.",
    
    "When should I see a doctor immediately?": "Seek emergency care if you experience:\n\n⚠️ Chest pain or pressure\n⚠️ Difficulty breathing\n⚠️ Sudden severe headache\n⚠️ Sudden vision changes\n⚠️ Difficulty speaking\n⚠️ Weakness on one side of body\n⚠️ High fever with stiff neck\n⚠️ Severe allergic reaction\n⚠️ Thoughts of harming yourself\n\nFor any concerning symptoms, it's better to be safe and seek medical attention.",
    
    "How much water should I drink daily?": "General guideline: 8-10 cups (2-2.5 liters) per day. However, needs vary based on:\n\n• Activity level (more if active)\n• Climate (more in hot weather)\n• Health conditions\n• Pregnancy/breastfeeding\n\nTips:\n• Drink when thirsty\n• Check urine color (pale yellow = hydrated)\n• Increase during illness or exercise\n• Eat water-rich foods (cucumber, watermelon)",
    
    "What are the warning signs of heart attack?": "Common heart attack warning signs:\n\n• Chest discomfort (pressure, squeezing, fullness)\n• Shortness of breath\n• Pain in arms, back, neck, jaw, or stomach\n• Cold sweat\n• Nausea or vomiting\n• Lightheadedness or dizziness\n• Unusual fatigue\n\nWomen may experience atypical symptoms like extreme fatigue. Call emergency services immediately if you suspect a heart attack.",
    
    "How can I boost my immune system?": "Key strategies to boost immunity:\n\n1. Sleep 7-9 hours nightly\n2. Eat balanced diet with fruits/vegetables\n3. Exercise regularly (150 min/week)\n4. Manage stress through meditation\n5. Get vitamin D (15 min sunlight)\n6. Eat zinc-rich foods\n7. Maintain good hygiene\n8. Limit alcohol\n9. Don't smoke\n10. Stay hydrated\n11. Include probiotics\n12. Reduce sugar intake",
    
    "What exercises are safe for beginners?": "Safe exercises for beginners:\n\n• Walking (start with 10-15 min daily)\n• Swimming - low impact\n• Stationary cycling\n• Gentle yoga\n• Light strength training with resistance bands\n• Water aerobics\n• Stretching exercises\n\nTips:\n• Start slow and gradually increase\n• Always warm up 5 minutes\n• Cool down after exercise\n• Listen to your body\n• Consult doctor before starting",
    
    "How to manage stress effectively?": "Effective stress management techniques:\n\n• Deep breathing exercises (5-10 min daily)\n• Meditation or mindfulness\n• Regular physical activity\n• Adequate sleep (7-8 hours)\n• Talking with friends/family\n• Engaging in hobbies\n• Limiting screen time\n• Professional counseling if needed\n• Time management\n• Journaling\n• Spending time in nature\n• Listening to music",
    
    "What are the early signs of cancer?": "Common cancer warning signs (CAUTION):\n\nC - Change in bowel or bladder habits\nA - A sore that doesn't heal\nU - Unusual bleeding or discharge\nT - Thickening or lump in breast/elsewhere\nI - Indigestion or difficulty swallowing\nO - Obvious change in wart or mole\nN - Nagging cough or hoarseness\n\nAlso: Unexplained weight loss, persistent fatigue, night sweats. These don't always mean cancer but warrant a check-up.",
    
    "How to get better sleep?": "Tips for better sleep:\n\n• Stick to consistent sleep schedule\n• Create relaxing bedtime routine\n• Make bedroom dark, quiet, cool\n• Avoid screens 1 hour before bed\n• Limit caffeine after 2 PM\n• Avoid heavy meals before bed\n• Exercise earlier in day\n• Manage stress\n• Use comfortable bedding\n• Consider white noise if needed\n• Get morning sunlight exposure",
    
    "What vitamins should I take daily?": "Essential vitamins and minerals:\n\n• Vitamin D - bone health, immunity\n• Vitamin B12 - energy, nerve function\n• Vitamin C - immunity, skin health\n• Calcium - bone health\n• Iron - blood health (if deficient)\n• Omega-3 - heart, brain health\n• Magnesium - muscle function, sleep\n\nAlways consult doctor before starting supplements as needs vary by age, gender, and health conditions.",
    
    "How to lose weight healthily?": "Healthy weight loss tips:\n\n• Create calorie deficit (500-750 kcal/day)\n• Eat protein with every meal\n• Increase fiber intake\n• Drink water before meals\n• Exercise 150-300 min/week\n• Get adequate sleep\n• Manage stress\n• Eat mindfully, slowly\n• Limit processed foods\n• Keep food diary\n• Set realistic goals (1-2 lbs/week)\n• Stay consistent, not perfect",
    
    "What causes high cholesterol?": "Factors that can raise cholesterol:\n\n• Diet high in saturated/trans fats\n• Lack of physical activity\n• Obesity or overweight\n• Smoking\n• Age (risk increases with age)\n• Family history\n• Certain medical conditions\n• Some medications\n\nLifestyle changes can help: healthy diet, exercise, weight management, quitting smoking.",
    
    "How to prevent cold and flu?": "Prevention strategies:\n\n• Wash hands frequently\n• Avoid touching face\n• Get annual flu vaccine\n• Stay away from sick people\n• Boost immunity (sleep, nutrition)\n• Disinfect surfaces\n• Use hand sanitizer\n• Cover coughs and sneezes\n• Don't share personal items\n• Stay home when sick\n• Wear mask during outbreaks",
    
    "What is normal blood pressure?": "Blood pressure categories:\n\nNormal: Less than 120/80 mmHg\nElevated: 120-129/less than 80\nHigh BP Stage 1: 130-139/80-89\nHigh BP Stage 2: 140+/90+\nHypertensive crisis: 180+/120+\n\nRegular monitoring is important. If readings are consistently high, consult your doctor.",
    
    "How to quit smoking?": "Steps to quit smoking:\n\n1. Set a quit date\n2. Tell friends/family for support\n3. Remove triggers\n4. Use nicotine replacement if needed\n5. Try medications (consult doctor)\n6. Join support groups\n7. Use apps for tracking\n8. Exercise to reduce cravings\n9. Practice stress management\n10. Reward milestones\n11. Don't give up if you slip",
    
    "What are symptoms of depression?": "Common depression symptoms:\n\n• Persistent sad, anxious mood\n• Loss of interest in activities\n• Changes in appetite/weight\n• Sleep disturbances\n• Fatigue, low energy\n• Feelings of worthlessness\n• Difficulty concentrating\n• Physical aches\n• Thoughts of death/suicide\n\nIf you experience these, please reach out to a mental health professional.",
    
    "How to reduce anxiety naturally?": "Natural anxiety relief:\n\n• Deep breathing exercises\n• Progressive muscle relaxation\n• Regular exercise\n• Adequate sleep\n• Limit caffeine and alcohol\n• Practice mindfulness\n• Connect with others\n• Spend time in nature\n• Journal thoughts\n• Listen to calming music\n• Try aromatherapy\n• Consider therapy if persistent",
    
    "What foods help with digestion?": "Digestion-friendly foods:\n\n• Yogurt (probiotics)\n• Ginger - anti-nausea\n• Peppermint - soothes digestive tract\n• Whole grains - fiber\n• Leafy greens - magnesium\n• Papaya - digestive enzymes\n• Bananas - easily digestible\n• Fennel seeds - reduce bloating\n• Bone broth - gut healing\n• Fermented foods - kimchi, kefir\n\nDrink plenty of water and eat slowly."
}

# ==================== HEALTH QUOTES ====================
health_quotes = [
    "The greatest wealth is health. - Virgil",
    "Take care of your body. It's the only place you have to live. - Jim Rohn",
    "Health is not valued till sickness comes. - Thomas Fuller",
    "A healthy outside starts from the inside. - Robert Urich",
    "The first wealth is health. - Ralph Waldo Emerson",
    "He who has health has hope; and he who has hope has everything. - Arabian Proverb",
    "Your body hears everything your mind says. - Naomi Judd",
    "Health is a state of complete harmony of the body, mind and spirit. - B.K.S. Iyengar",
    "The human body is the best picture of the human soul. - Ludwig Wittgenstein",
    "Wellness is the complete integration of body, mind, and spirit. - Greg Anderson",
    "A healthy attitude is contagious but don't wait to catch it from others. Be a carrier. - Tom Stoppard",
    "It is health that is real wealth and not pieces of gold and silver. - Mahatma Gandhi",
    "The secret of health for both mind and body is not to mourn the past, worry about the future, or anticipate troubles, but to live in the present moment wisely and earnestly. - Buddha",
    "To keep the body in good health is a duty... otherwise we shall not be able to keep our mind strong and clear. - Buddha",
    "Physical fitness is not only one of the most important keys to a healthy body, it is the basis of dynamic and creative intellectual activity. - John F. Kennedy"
]

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html', quote=random.choice(health_quotes))

@app.route('/disease-prediction')
def disease_prediction():
    """Disease prediction page"""
    return render_template('disease_prediction.html')

@app.route('/predict-disease', methods=['POST'])
def predict_disease():
    """Handle disease prediction request"""
    try:
        data = request.json
        
        # Simple rule-based prediction for hackathon
        risk_score = 0
        recommendations = []
        
        # Age factor
        age = float(data['age'])
        if age > 60:
            risk_score += 25
            recommendations.append("🔴 Age over 60 significantly increases risk. Regular check-ups every 6 months are essential.")
        elif age > 50:
            risk_score += 20
            recommendations.append("🟠 Age over 50. Annual health screenings recommended.")
        elif age > 40:
            risk_score += 15
            recommendations.append("🟡 Age over 40. Get regular health check-ups.")
        elif age > 30:
            risk_score += 5
            recommendations.append("🟢 Maintain healthy lifestyle habits.")
        
        # Blood Pressure
        bp = float(data['blood_pressure'])
        if bp > 180:
            risk_score += 30
            recommendations.append("🔴 CRITICAL: Blood pressure is dangerously high. Seek immediate medical attention!")
        elif bp > 140:
            risk_score += 20
            recommendations.append("🔴 Blood pressure is very high. Consult doctor immediately and reduce sodium intake.")
        elif bp > 130:
            risk_score += 10
            recommendations.append("🟠 Blood pressure is elevated. Monitor regularly and consider lifestyle changes.")
        elif bp < 90:
            risk_score += 5
            recommendations.append("🟡 Blood pressure is low. Ensure adequate hydration and consult if symptomatic.")
        
        # Cholesterol
        chol = float(data['cholesterol'])
        if chol > 300:
            risk_score += 30
            recommendations.append("🔴 CRITICAL: Cholesterol extremely high. Immediate medical intervention needed.")
        elif chol > 240:
            risk_score += 20
            recommendations.append("🔴 Cholesterol is very high. Need medication and strict diet control.")
        elif chol > 200:
            risk_score += 10
            recommendations.append("🟠 Cholesterol is borderline. Focus on low-fat diet and exercise.")
        elif chol < 150:
            recommendations.append("🟢 Great! Your cholesterol is at optimal levels.")
        
        # Blood Sugar
        sugar = float(data['blood_sugar'])
        if sugar > 300:
            risk_score += 35
            recommendations.append("🔴 CRITICAL: Blood sugar dangerously high. Immediate medical attention needed!")
        elif sugar > 200:
            risk_score += 25
            recommendations.append("🔴 Blood sugar critically high. Immediate medical attention needed.")
        elif sugar > 126:
            risk_score += 20
            recommendations.append("🔴 Blood sugar indicates diabetes. Consult doctor and monitor regularly.")
        elif sugar > 100:
            risk_score += 10
            recommendations.append("🟠 Blood sugar is prediabetic. Reduce sugar and carbs, increase exercise.")
        else:
            recommendations.append("🟢 Your blood sugar is in normal range.")
        
        # Heart Rate
        hr = float(data['heart_rate'])
        if hr > 120:
            risk_score += 20
            recommendations.append("🔴 Heart rate is dangerously high. Seek medical attention.")
        elif hr > 100:
            risk_score += 10
            recommendations.append("🟠 Heart rate is high. Practice relaxation and avoid caffeine.")
        elif hr < 50:
            risk_score += 10
            recommendations.append("🟠 Heart rate is low. Consult doctor if you feel dizzy or fatigued.")
        elif hr < 60:
            risk_score += 5
            recommendations.append("🟡 Heart rate is slightly low. Monitor for symptoms.")
        else:
            recommendations.append("🟢 Your heart rate is in normal range.")
        
        # BMI
        bmi = float(data['bmi'])
        if bmi > 40:
            risk_score += 30
            recommendations.append("🔴 BMI indicates severe obesity. Urgent weight management program needed.")
        elif bmi > 30:
            risk_score += 20
            recommendations.append("🔴 BMI indicates obesity. Weight loss program with doctor supervision recommended.")
        elif bmi > 25:
            risk_score += 10
            recommendations.append("🟠 BMI indicates overweight. Aim for gradual weight loss through diet and exercise.")
        elif bmi < 18.5:
            risk_score += 10
            recommendations.append("🟠 BMI indicates underweight. Consult nutritionist for healthy weight gain.")
        else:
            recommendations.append("🟢 Your BMI is in healthy range.")
        
        # Chest Pain
        cp = int(data['chest_pain'])
        if cp == 3:  # Asymptomatic
            risk_score += 5
        elif cp == 2:  # Non-anginal
            risk_score += 15
            recommendations.append("🟡 Non-anginal chest pain reported. Monitor and consult if persistent.")
        elif cp == 1:  # Atypical angina
            risk_score += 25
            recommendations.append("🔴 Atypical angina symptoms. Cardiac evaluation recommended.")
        elif cp == 0:  # Typical angina
            risk_score += 35
            recommendations.append("🔴 CRITICAL: Typical angina symptoms. Immediate cardiac evaluation needed!")
        
        # Gender factor
        gender = data['gender']
        if gender == 'Male' and age > 45:
            risk_score += 5
            recommendations.append("🟡 Men over 45 have higher heart disease risk. Regular cardiac screening recommended.")
        elif gender == 'Female' and age > 55:
            risk_score += 5
            recommendations.append("🟡 Women over 55 have increased cardiovascular risk. Regular check-ups important.")
        
        # Cap risk score at 100
        risk_score = min(risk_score, 100)
        
        # Add general recommendations based on score
        if risk_score > 80:
            recommendations.append("🚨 CRITICAL: Multiple severe risk factors detected. See doctor immediately!")
        elif risk_score > 70:
            recommendations.append("⚠️ HIGH RISK: Schedule doctor appointment within 24 hours.")
        elif risk_score > 60:
            recommendations.append("⚠️ HIGH RISK: See doctor within this week.")
        elif risk_score > 50:
            recommendations.append("⚠️ MODERATE-HIGH RISK: Schedule doctor appointment soon.")
        elif risk_score > 40:
            recommendations.append("⚡ MODERATE RISK: Focus on lifestyle improvements and monitoring.")
        elif risk_score > 30:
            recommendations.append("📊 MODERATE RISK: Maintain healthy habits and regular check-ups.")
        elif risk_score > 20:
            recommendations.append("✅ LOW RISK: Keep up the good work with healthy lifestyle.")
        else:
            recommendations.append("🌟 VERY LOW RISK: Excellent! Maintain your healthy habits.")
        
        # Add universal recommendations
        recommendations.append("💪 Regular exercise (30 min/day, 5 days/week) - walking, swimming, or cycling")
        recommendations.append("🥗 Balanced diet rich in fruits, vegetables, whole grains, and lean proteins")
        recommendations.append("💧 Stay hydrated - drink 8-10 glasses of water daily")
        recommendations.append("😴 Get adequate sleep - 7-8 hours per night")
        recommendations.append("🧘 Manage stress through meditation, yoga, or deep breathing")
        
        return jsonify({
            'success': True,
            'risk_score': risk_score,
            'risk_level': 'Critical' if risk_score > 80 else 'High' if risk_score > 60 else 'Moderate' if risk_score > 40 else 'Low',
            'recommendations': recommendations[:8]  # Limit to 8 recommendations
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/symptom-checker')
def symptom_checker():
    """Symptom checker page"""
    # Get all unique symptoms from database
    all_symptoms = sorted(list(set([symptom for disease in symptom_database.values() for symptom in disease['symptoms']])))
    return render_template('symptom_checker.html', symptoms=all_symptoms)

@app.route('/check-symptoms', methods=['POST'])
def check_symptoms():
    """Handle symptom checking request"""
    try:
        selected_symptoms = request.json['symptoms']
        
        # Find matching diseases
        matches = []
        for disease, info in symptom_database.items():
            matching_symptoms = set(selected_symptoms) & set(info['symptoms'])
            matching_count = len(matching_symptoms)
            
            if matching_count > 0:
                confidence = (matching_count / len(info['symptoms'])) * 100
                
                # Combine prevention tips
                prevention_tips = info['tips'] + [
                    "✅ Regular health check-ups every 6 months",
                    "✅ Maintain healthy lifestyle with balanced diet",
                    "✅ Follow doctor's advice and take prescribed medications",
                    "✅ Stay physically active (30 min daily)",
                    "✅ Get adequate sleep (7-8 hours)",
                    "✅ Manage stress through relaxation techniques"
                ]
                
                matches.append({
                    'disease': disease,
                    'confidence': round(confidence, 1),
                    'matched_symptoms': list(matching_symptoms),
                    'all_symptoms': info['symptoms'],
                    'prevention': prevention_tips[:6],  # Top 6 prevention tips
                    'diet': info['diet'],
                    'medicines': info['medicines']
                })
        
        # Sort by confidence (highest first)
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        
        return jsonify({'success': True, 'matches': matches[:5]})  # Return top 5 matches
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/chatbot')
def chatbot():
    """Chatbot page"""
    return render_template('chatbot.html', questions=list(chatbot_responses.keys()))

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat requests"""
    question = request.json['question']
    response = chatbot_responses.get(question, 
        "I'm sorry, I don't have specific information about that. Please consult a healthcare professional for personalized advice. You can also try asking about common health topics like symptoms, prevention, diet, exercise, or medications.")
    return jsonify({'response': response})

# ==================== REPORT DASHBOARD ROUTES ====================

@app.route('/report-dashboard')
def report_dashboard():
    """Report dashboard page"""
    return render_template('report_dashboard.html')

@app.route('/generate-report', methods=['POST'])
def generate_report():
    """Generate health report"""
    try:
        user_data = request.json
        
        # Calculate health score
        health_score = 100
        
        if 'blood_pressure' in user_data and user_data['blood_pressure'] != 'Not provided':
            bp = float(user_data['blood_pressure'])
            if bp > 180: health_score -= 30
            elif bp > 160: health_score -= 25
            elif bp > 140: health_score -= 20
            elif bp > 130: health_score -= 10
            elif bp < 90: health_score -= 5
        
        if 'cholesterol' in user_data and user_data['cholesterol'] != 'Not provided':
            chol = float(user_data['cholesterol'])
            if chol > 300: health_score -= 30
            elif chol > 240: health_score -= 20
            elif chol > 200: health_score -= 10
        
        if 'blood_sugar' in user_data and user_data['blood_sugar'] != 'Not provided':
            sugar = float(user_data['blood_sugar'])
            if sugar > 300: health_score -= 35
            elif sugar > 200: health_score -= 25
            elif sugar > 126: health_score -= 20
            elif sugar > 100: health_score -= 10
        
        if 'bmi' in user_data and user_data['bmi'] != 'Not provided':
            bmi = float(user_data['bmi'])
            if bmi > 40: health_score -= 30
            elif bmi > 30: health_score -= 20
            elif bmi > 25: health_score -= 10
            elif bmi < 18.5: health_score -= 10
        
        if 'age' in user_data and user_data['age'] != 'Not provided':
            age = float(user_data['age'])
            if age > 70: health_score -= 10
            elif age > 60: health_score -= 8
            elif age > 50: health_score -= 5
        
        # Ensure score is between 0-100
        health_score = max(0, min(100, health_score))
        
        # Determine health status
        if health_score >= 90:
            health_status = "🌟 Excellent"
            status_color = "#4caf50"
        elif health_score >= 80:
            health_status = "✅ Very Good"
            status_color = "#8bc34a"
        elif health_score >= 70:
            health_status = "👍 Good"
            status_color = "#ffc107"
        elif health_score >= 60:
            health_status = "⚠️ Fair"
            status_color = "#ff9800"
        elif health_score >= 50:
            health_status = "⚡ Below Average"
            status_color = "#f44336"
        elif health_score >= 40:
            health_status = "🔴 Poor"
            status_color = "#d32f2f"
        else:
            health_status = "🚨 Critical"
            status_color = "#b71c1c"
        
        report = {
            'user_details': user_data,
            'health_score': health_score,
            'health_status': health_status,
            'status_color': status_color,
            'generated_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'recommendations': [
                "🏃 Maintain regular exercise routine (30 min/day, 5 days/week)",
                "🥗 Follow a balanced diet rich in fruits, vegetables, and whole grains",
                "💧 Stay hydrated (8-10 glasses of water daily)",
                "😴 Get adequate sleep (7-9 hours per night)",
                "🏥 Schedule regular health check-ups annually",
                "🧘 Manage stress through meditation or yoga",
                "🚭 Avoid smoking and limit alcohol consumption",
                "📊 Monitor your health parameters regularly",
                "💊 Take prescribed medications as directed",
                "👨‍⚕️ Consult healthcare providers for any concerns"
            ]
        }
        
        return jsonify({'success': True, 'report': report})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/download-report', methods=['POST'])
def download_report():
    """Download report as PDF"""
    try:
        report_data = request.json
        
        # Create PDF
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font('Arial', 'B', 20)
        pdf.cell(190, 15, 'Health Report - AI Health Assistant', 0, 1, 'C')
        pdf.ln(5)
        
        # Date
        pdf.set_font('Arial', '', 11)
        pdf.cell(190, 8, f"Generated on: {report_data['generated_date']}", 0, 1, 'C')
        pdf.ln(10)
        
        # Health Score
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(190, 10, f"Health Score: {report_data['health_score']}/100", 0, 1, 'L')
        pdf.set_font('Arial', 'B', 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(190, 8, f"Health Status: {report_data['health_status']}", 0, 1, 'L')
        pdf.set_text_color(0, 0, 0)
        pdf.ln(10)
        
        # User Details
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(190, 10, 'User Details:', 0, 1, 'L')
        pdf.set_font('Arial', '', 11)
        
        for key, value in report_data['user_details'].items():
            if key != 'chest_pain':
                pdf.cell(190, 8, f"{key.replace('_', ' ').title()}: {value}", 0, 1, 'L')
        pdf.ln(10)
        
        # Recommendations
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(190, 10, 'Health Recommendations:', 0, 1, 'L')
        pdf.set_font('Arial', '', 11)
        
        for rec in report_data['recommendations']:
            pdf.multi_cell(190, 8, f"• {rec}")
        
        # Footer
        pdf.set_y(-30)
        pdf.set_font('Arial', 'I', 8)
        pdf.cell(0, 10, 'This report is generated by AI. Please consult healthcare professionals for medical advice.', 0, 0, 'C')
        
        # Generate PDF output
        pdf_output = pdf.output(dest='S').encode('latin1')
        
        # Create response with proper headers for download
        response = make_response(pdf_output)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=health_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        response.headers['Content-Length'] = len(pdf_output)
        
        return response
        
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ERROR HANDLERS ====================
@app.errorhandler(404)
def not_found_error(error):
    return render_template('index.html', quote=random.choice(health_quotes), error="Page not found. Please navigate using the menu above.")

@app.errorhandler(500)
def internal_error(error):
    return render_template('index.html', quote=random.choice(health_quotes), error="Internal server error. Please try again later.")

# ==================== MAIN ====================
if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Personalized AI Health Assistant")
    print("=" * 50)
    print(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📁 Database loaded with {len(symptom_database)} diseases")
    print(f"💬 Chatbot trained with {len(chatbot_responses)} responses")
    print(f"📊 Server running at: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)