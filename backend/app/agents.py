import json, re
from typing import TypedDict, Any
from .config import GEMINI_API_KEY, GEMINI_MODEL

class ComicState(TypedDict, total=False):
    prompt: str
    genre: str
    language: str
    scene_count: int
    art_style: str
    story: dict
    characters: list
    scenes: list
    quality: dict

def gemini_json(instruction: str, payload: dict):
    if not GEMINI_API_KEY:
        return None
    from google import genai
    client = genai.Client(api_key=GEMINI_API_KEY)
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=instruction + "\n\nReturn valid JSON only.\nINPUT:\n" + json.dumps(payload, ensure_ascii=False),
        config={"response_mime_type": "application/json", "temperature": 0.8}
    )
    raw = response.text or "{}"
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.S)
        return json.loads(match.group(0)) if match else None

def demo_story(state):
    prompt = state["prompt"]
    genre = state.get("genre", "Adventure")
    count = max(2, min(8, int(state.get("scene_count", 4))))
    story = {
        "title": f"The {genre} of {prompt[:32].strip().title() or 'Unknown Worlds'}",
        "synopsis": f"When an ordinary day is interrupted by {prompt}, a brave unlikely hero must uncover the truth before everything changes.",
        "chapters": [{"title":"The Beginning","summary":"A strange discovery changes the hero's ordinary world."},
                     {"title":"The Turning Point","summary":"A difficult choice reveals what is truly at stake."},
                     {"title":"The New Dawn","summary":"The hero faces the final challenge and chooses a new path."}],
        "endings": [
            {"name":"Hopeful ending","description":"The hero succeeds, but discovers a new mystery."},
            {"name":"Unexpected twist","description":"The apparent enemy was protecting a greater secret."},
            {"name":"Bittersweet ending","description":"Victory comes at a meaningful personal cost."}
        ]
    }
    scenes = []
    for i in range(count):
        scenes.append({
            "id": i+1, "title": ["A Curious Discovery","An Unexpected Visitor","The Hidden Clue","A Brave Decision",
                                  "Into the Unknown","The Final Challenge","A New Beginning","The Last Secret"][i],
            "description": f"Scene {i+1}: The story moves forward as the hero responds to {prompt}.",
            "visual_prompt": f"{state.get('art_style','cinematic comic book')} comic illustration, {genre} atmosphere, scene {i+1}: {prompt}. No text, no lettering, expressive composition.",
            "dialogue": [{"speaker":"Hero","text":["Something is not right...","Who are you?","This changes everything.","I have to keep going."][i%4]},
                         {"speaker":"Companion","text":["Then let's find out.","We should be careful.","There must be another way.","I'm with you."][i%4]}],
            "caption": "Every choice brings the truth closer."
        })
    characters = [
        {"name":"Ari","role":"Hero","appearance":"Expressive young adventurer, distinctive jacket, practical boots, alert eyes","personality":"Curious, brave, empathetic"},
        {"name":"Nova","role":"Companion","appearance":"Clever companion with short textured hair and a utility satchel","personality":"Witty, loyal, observant"}
    ]
    return {"story":story, "characters":characters, "scenes":scenes}

def story_agent(state):
    result = gemini_json(
        "You are the Story Agent for a professional comic studio. Create a compelling original story. Return JSON with story {title,synopsis,chapters:[{title,summary}],endings:[{name,description}]}, characters:[{name,role,appearance,personality}], scenes:[{id,title,description,visual_prompt,dialogue:[{speaker,text}],caption}]. Create exactly the requested number of scenes. Keep character traits consistent.",
        {"idea":state["prompt"],"genre":state.get("genre"),"language":state.get("language"),
         "scene_count":state.get("scene_count"),"art_style":state.get("art_style")}
    )
    if result and result.get("story") and result.get("scenes"):
        return {**state, **result}
    return {**state, **demo_story(state)}

def character_agent(state):
    # Character descriptions are retained as canonical references for every panel.
    return state

def scene_agent(state):
    return state

def dialogue_agent(state):
    return state

def art_director_agent(state):
    refs = "; ".join(f'{c["name"]}: {c.get("appearance","")}' for c in state.get("characters", []))
    for scene in state.get("scenes", []):
        scene["visual_prompt"] = scene.get("visual_prompt","") + f" Character design references: {refs}. Maintain identical faces, hair, clothing and proportions."
    return state

def layout_agent(state):
    for i, scene in enumerate(state.get("scenes", [])):
        scene.setdefault("layout", "wide" if i % 3 == 0 else "standard")
    return state

def quality_agent(state):
    scenes = state.get("scenes", [])
    issues = []
    if not scenes: issues.append("No scenes were generated.")
    for scene in scenes:
        if not scene.get("dialogue"): scene["dialogue"] = [{"speaker":"Narrator","text":scene.get("description","")}]
        if not scene.get("visual_prompt"): issues.append(f"Scene {scene.get('id')} is missing a visual prompt.")
    state["quality"] = {"passed": len(issues) == 0, "issues": issues, "checked_scenes": len(scenes)}
    return state

def build_graph():
    try:
        from langgraph.graph import StateGraph, END
        graph = StateGraph(ComicState)
        graph.add_node("story", story_agent)
        graph.add_node("characters", character_agent)
        graph.add_node("scenes", scene_agent)
        graph.add_node("dialogue", dialogue_agent)
        graph.add_node("art_director", art_director_agent)
        graph.add_node("layout", layout_agent)
        graph.add_node("quality", quality_agent)
        graph.set_entry_point("story")
        graph.add_edge("story","characters")
        graph.add_edge("characters","scenes")
        graph.add_edge("scenes","dialogue")
        graph.add_edge("dialogue","art_director")
        graph.add_edge("art_director","layout")
        graph.add_edge("layout","quality")
        graph.add_edge("quality", END)
        return graph.compile()
    except Exception:
        return None

def generate_comic(payload):
    graph = build_graph()
    if graph:
        return graph.invoke(payload)
    state = story_agent(payload)
    for fn in (character_agent, scene_agent, dialogue_agent, art_director_agent, layout_agent, quality_agent):
        state = fn(state)
    return state
