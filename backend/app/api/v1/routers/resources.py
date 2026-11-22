from fastapi import APIRouter
from app.safety.constants import CRISIS_RESOURCES, NON_CLINICAL_DISCLAIMER

router = APIRouter(prefix="/resources", tags=["Wellness & Crisis Resources"])

PSYCHOEDUCATION_ARTICLES = [
    {
        "id": "understanding-anxiety",
        "title": "Understanding the Nervous System & Everyday Anxiety",
        "category": "Emotional Awareness",
        "read_time": "4 min",
        "summary": "How our sympathetic and parasympathetic nervous systems react to modern stress, and simple ways to signal safety to your body.",
        "content": (
            "When we experience stress, our body's fight-or-flight response activates, elevating heart rate "
            "and narrowing focus. This is a natural survival mechanism, not a flaw. By deliberately lengthening our "
            "exhalations, we activate the vagus nerve and invite the rest-and-digest response. "
            "Remember: everyday anxiety is a bodily signal, not an identity."
        ),
    },
    {
        "id": "grounding-54321",
        "title": "The 5-4-3-2-1 Sensory Grounding Technique",
        "category": "Grounding Practices",
        "read_time": "3 min",
        "summary": "A reliable, somatic method to anchor your attention to the present moment whenever thoughts feel overwhelming.",
        "content": (
            "Whenever thoughts race, gently bring your focus back to physical reality:\n"
            "• 5 things you can see around the room\n"
            "• 4 things you can physically touch (the texture of your shirt, the cool desk, your feet on the floor)\n"
            "• 3 things you can hear (distant traffic, a fan, birds)\n"
            "• 2 things you can smell or like the scent of\n"
            "• 1 thing you can taste or take a sip of water\n\n"
            "Notice how this simple sequence pulls attention away from abstract worries into tangible presence."
        ),
    },
    {
        "id": "sleep-hygiene-essentials",
        "title": "Restorative Sleep & Emotional Resilience",
        "category": "Lifestyle & Sleep",
        "read_time": "5 min",
        "summary": "The profound link between deep rest and emotional regulation, with practical tips for winding down your mind at night.",
        "content": (
            "Sleep is the biological foundation of emotional resilience. During REM sleep, our brain processes emotional memories. "
            "Small changes make a large difference: dim bright overhead lights 1 hour before sleep, avoid emotional debates late at night, "
            "and try brain-dumping tomorrow's to-do list onto paper before getting into bed."
        ),
    },
    {
        "id": "combating-burnout",
        "title": "Recognizing the Subtle Creep of Burnout",
        "category": "Work & Boundaries",
        "read_time": "4 min",
        "summary": "Differentiating ordinary tiredness from chronic emotional depletion, and how to start rebuilding healthy personal margins.",
        "content": (
            "Burnout rarely arrives overnight; it whispers through cynicism, emotional detachment, and feeling like every request is a mountain. "
            "True recovery isn't just taking a weekend off—it requires examining where your boundaries have eroded. "
            "Start by identifying one non-essential commitment you can release or delegate this week."
        ),
    },
]

BREATHING_EXERCISES = [
    {
        "id": "box-breathing",
        "name": "Box Breathing",
        "tagline": "Equal-part respiration for rapid calm and focus",
        "inhale": 4,
        "hold": 4,
        "exhale": 4,
        "hold_empty": 4,
        "cycles": 4,
        "description": "Used by high-stress professionals and meditators alike to steady the heart rate and calm racing thoughts.",
    },
    {
        "id": "relaxing-478",
        "name": "4-7-8 Relaxing Breath",
        "tagline": "Natural tranquilizer for the nervous system",
        "inhale": 4,
        "hold": 7,
        "exhale": 8,
        "hold_empty": 0,
        "cycles": 4,
        "description": "Extended exhalation stimulates the parasympathetic nervous system, easing acute tension and preparing for restful sleep.",
    },
    {
        "id": "calm-deep",
        "name": "Deep Grounding Breath",
        "tagline": "Gentle, balanced rhythm for everyday grounding",
        "inhale": 5,
        "hold": 2,
        "exhale": 5,
        "hold_empty": 2,
        "cycles": 5,
        "description": "A soothing rhythm that restores a steady breath pace without requiring long breath holds.",
    },
]


@router.get("/crisis")
def get_crisis_resources():
    return {
        "disclaimer": NON_CLINICAL_DISCLAIMER,
        "primary_helpline": "Tele-MANAS: 14416 (India 24/7 National Mental Health Helpline)",
        "resources": CRISIS_RESOURCES,
    }


@router.get("/psychoeducation")
def get_psychoeducation():
    return PSYCHOEDUCATION_ARTICLES


@router.get("/exercises")
def get_exercises():
    return BREATHING_EXERCISES
