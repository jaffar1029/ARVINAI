"""
LangGraph agent workflow for personalized learning path generation.
"""

from typing import TypedDict
import uuid

from langgraph.graph import END, StateGraph

from app.services.llm_service import llm_service
from app.services.vectordb_service import vectordb_service
from app.services.search_service import search_service
from app.services.validation_service import validation_service
from app.utils.logger import logger


class AgenticState(TypedDict, total=False):
    """State object passed between agents."""

    user_id: int
    user_query: str
    target_role: str
    user_skills: list[dict]  # {skill_name, proficiency_level}
    missing_skills: list[str] # Explicit missing skills
    skill_gaps: list[dict]  # {skill_name, gap, importance}
    retrieved_resources: list[dict]
    ranked_resources: dict[str, list[dict]]  # skill_name -> resources
    learning_path: dict
    current_step: str
    error: str | None
    
    # Intermediate analysis results
    user_query_analysis: dict
    learning_sequence: list[str]
    total_estimated_hours: int | float


async def query_understanding_node(state: AgenticState) -> AgenticState:
    """
    Agent 1: Parse and understand user's learning goal.
    """
    try:
        logger.info(f"Query Understanding Node - User: {state['user_id']}")

        prompt = f"""Analyze this learning request and extract key information:

User Query: "{state.get('user_query', '')}"
Target Role: {state.get('target_role', 'Not specified')}

Extract:
1. Primary learning goal
2. Time constraints (if mentioned)
3. Specific interests or focus areas
4. Current skill level indicators

Return JSON: {{
  "goal": "...",
  "time_constraint": "...",
  "focus_areas": [...],
  "urgency": "low|medium|high"
}}"""

        analysis = await llm_service.generate_json(prompt)

        # Update state
        state["user_query_analysis"] = analysis
        state["current_step"] = "query_understanding_complete"

        logger.info("Query understanding complete")
        return state

    except Exception as e:
        logger.error(f"Query understanding error: {e}")
        state["error"] = str(e)
        return state


async def skill_gap_analysis_node(state: AgenticState) -> AgenticState:
    """
    Agent 2: Analyze skill gaps between current and required skills.
    """
    try:
        logger.info("Skill Gap Analysis Node")

        # Format current skills
        current_skills_str = "\n".join(
            [
                f"- {s['skill_name']}: {s['proficiency_level']}/100"
                for s in state["user_skills"]
            ]
        )
        
        # Format explicit missing skills if provided
        missing_skills_str = ""
        if state.get("missing_skills"):
            missing_skills_str = "\nExplicitly Missing Skills (Must Include):\n" + "\n".join(
                [f"- {s}" for s in state["missing_skills"]]
            )

        prompt = f"""Analyze skill gaps for target role: {state['target_role']}

Current Skills:
{current_skills_str}

{missing_skills_str}

Target Role: {state['target_role']}

Identify:
1. Critical skills missing (required for role) - PRIORITIZE the "Explicitly Missing Skills" listed above.
2. Skills needing improvement (current < 70)
3. Logical learning sequence based on INDUSTRY STANDARDS (e.g., Foundational -> Core -> Advanced -> Specialized)
4. Estimated time to achieve competency for each

Return JSON: {{
  "skill_gaps": [
    {{
      "skill_name": "...",
      "current_level": 0,
      "required_level": 80,
      "gap": 80,
      "importance": "critical|important|nice-to-have",
      "priority": 1,
      "estimated_hours": 40,
      "prerequisites": ["..."]
    }}
  ],
  "learning_sequence": ["skill1", "skill2", ...],
  "total_estimated_hours": 200
}}"""

        gap_analysis = await llm_service.generate_json(prompt)

        state["skill_gaps"] = gap_analysis.get("skill_gaps", [])
        state["learning_sequence"] = gap_analysis.get("learning_sequence", [])
        state["total_estimated_hours"] = gap_analysis.get("total_estimated_hours", 0)
        state["current_step"] = "skill_gap_analysis_complete"

        logger.info(f"Identified {len(state['skill_gaps'])} skill gaps")
        return state

    except Exception as e:
        logger.error(f"Skill gap analysis error: {e}")
        state["error"] = str(e)
        return state


async def retrieval_node(state: AgenticState) -> AgenticState:
    """
    Agent 3: Retrieve relevant learning resources from vector DB.
    """
    try:
        logger.info("Retrieval Node")

        all_resources = []

        # Retrieve resources for each skill gap
        for skill_gap in state["skill_gaps"][:10]:  # Limit to top 10 skills
            skill_name = skill_gap["skill_name"]

            # Query vector DB
            query = f"Learn {skill_name} tutorial course beginner intermediate"
            resources = vectordb_service.search_resources(
                query=query, n_results=5, skill_filter=skill_name
            )

            for resource in resources:
                resource["target_skill"] = skill_name
                all_resources.append(resource)

        state["retrieved_resources"] = all_resources
        state["current_step"] = "retrieval_complete"

        logger.info(f"Retrieved {len(all_resources)} resources from VectorDB")
        return state

    except Exception as e:
        logger.error(f"Retrieval error: {e}")
        state["error"] = str(e)
        return state


async def web_search_node(state: AgenticState) -> AgenticState:
    """
    Agent 3b: Search the web for missing resources.
    """
    try:
        logger.info("Web Search Node")
        
        current_resources = state.get("retrieved_resources", [])
        
        # Create a set of existing URLs for deduplication
        existing_urls = set()
        for res in current_resources:
            metadata = res.get("metadata", {})
            url = metadata.get("url")
            if url:
                existing_urls.add(url)

        resources_by_skill = {}
        for res in current_resources:
            skill = res.get("target_skill")
            if skill:
                resources_by_skill[skill] = resources_by_skill.get(skill, 0) + 1
        
        new_resources = []
        
        # Check which skills need more resources
        for skill_gap in state["skill_gaps"][:10]:
            skill_name = skill_gap["skill_name"]
            count = resources_by_skill.get(skill_name, 0)
            
            if count < 3: # If fewer than 3 resources, search web
                logger.info(f"Searching web for {skill_name} (found {count} so far)")
                query = f"best free learning resources for {skill_name} tutorial course"
                search_results = await search_service.search(query, max_results=5)
                
                for res in search_results:
                    url = res.get('href')
                    
                    # Validate URL before adding
                    is_valid = await validation_service.validate_url(url)
                    if not is_valid:
                        logger.warning(f"Skipping invalid web resource: {url}")
                        continue

                    # Create resource object
                    resource_id = str(uuid.uuid4())
                    title = res.get('title')
                    description = res.get('body')
                    
                    resource_obj = {
                        "id": resource_id,
                        "document": f"{title} - {description}",
                        "metadata": {
                            "title": title,
                            "url": url,
                            "type": "Web Resource",
                            "description": description
                        },
                        "target_skill": skill_name,
                        "distance": 0.0
                    }
                    
                    new_resources.append(resource_obj)
                    
                    # Store in VectorDB for future use
                    try:
                        vectordb_service.add_resource(
                            resource_id=resource_id,
                            title=title,
                            description=description,
                            skills=[skill_name],
                            metadata={
                                "title": title,
                                "url": url,
                                "type": "Web Resource",
                                "source": "web_search_agent"
                            }
                        )
                        logger.info(f"Persisted web resource to ChromaDB: {title}")
                    except Exception as db_err:
                        logger.warning(f"Failed to persist resource {title}: {db_err}")
        
        state["retrieved_resources"] = current_resources + new_resources
        state["current_step"] = "web_search_complete"
        logger.info(f"Added {len(new_resources)} resources from web search")
        return state
        
    except Exception as e:
        logger.error(f"Web search error: {e}")
        state["error"] = str(e)
        return state


async def validation_node(state: AgenticState) -> AgenticState:
    """
    Agent 3c: Validate resource URLs.
    """
    try:
        logger.info("Validation Node")
        
        all_resources = state.get("retrieved_resources", [])
        resources_to_validate = []
        
        # Extract URLs for validation
        for res in all_resources:
            metadata = res.get("metadata", {})
            url = metadata.get("url")
            if url:
                resources_to_validate.append({"url": url, "resource": res})
        
        # Validate
        logger.info(f"Validating {len(resources_to_validate)} URLs...")
        validated_list = await validation_service.validate_resources(
            [{"url": item["url"], "original": item["resource"]} for item in resources_to_validate]
        )
        
        # Reconstruct list with only valid resources
        valid_resources = [item["original"] for item in validated_list]
        
        # Identify invalid resources and remove from DB
        valid_ids = set(r["id"] for r in valid_resources if "id" in r)
        for res in all_resources:
            if "id" in res and res["id"] not in valid_ids:
                logger.info(f"Removing invalid resource from DB: {res.get('metadata', {}).get('title')}")
                try:
                    vectordb_service.delete_resource(res["id"])
                except Exception as e:
                    logger.warning(f"Failed to delete invalid resource {res['id']}: {e}")

        state["retrieved_resources"] = valid_resources
        state["current_step"] = "validation_complete"
        logger.info(f"Validation complete. Kept {len(valid_resources)}/{len(all_resources)} resources")
        return state
        
    except Exception as e:
        logger.error(f"Validation error: {e}")
        state["error"] = str(e)
        return state


async def ranking_node(state: AgenticState) -> AgenticState:
    """
    Agent 4: Rank and filter resources by quality and relevance.
    """
    try:
        logger.info("Ranking Node")

        # Group resources by skill and deduplicate
        resources_by_skill = {}
        seen_urls_by_skill = {}

        for resource in state["retrieved_resources"]:
            skill = resource["target_skill"]
            metadata = resource.get("metadata", {})
            url = metadata.get("url")

            if skill not in resources_by_skill:
                resources_by_skill[skill] = []
                seen_urls_by_skill[skill] = set()
            
            # Deduplicate based on URL if available
            if url:
                if url in seen_urls_by_skill[skill]:
                    continue
                seen_urls_by_skill[skill].add(url)
            
            resources_by_skill[skill].append(resource)

        # Rank resources for each skill
        ranked_by_skill = {}

        for skill_name, resources in resources_by_skill.items():
            if not resources:
                continue

            # Format resources for LLM
            resource_summaries = []
            for i, res in enumerate(resources):
                metadata = res.get("metadata", {})
                summary = (
                    f"{i+1}. {metadata.get('title', 'Unknown')} "
                    f"({metadata.get('type', 'resource')} - {metadata.get('difficulty', 'unknown')})"  # noqa: E501
                )
                resource_summaries.append(summary)

            prompt = f"""Rank these {len(resources)} learning resources for "{skill_name}" by educational value:  # noqa: E501

{chr(10).join(resource_summaries)}

Consider:
- Relevance to {skill_name}
- Quality indicators
- Difficulty progression (beginner → advanced)
- Resource type diversity

Return top 3 resource numbers as JSON: {{"rankings": [3, 1, 5]}}"""

            try:
                ranking_result = await llm_service.generate_json(prompt)
                rankings = ranking_result.get("rankings", [1, 2, 3])

                # Reorder resources
                ranked_resources = []
                for rank in rankings[:3]:
                    if 1 <= rank <= len(resources):
                        ranked_resources.append(resources[rank - 1])

                ranked_by_skill[skill_name] = ranked_resources
            except Exception as e:
                logger.warning(f"Ranking error for {skill_name}: {e}")
                ranked_by_skill[skill_name] = resources[:3]

        state["ranked_resources"] = ranked_by_skill
        state["current_step"] = "ranking_complete"

        logger.info("Ranking complete")
        return state

    except Exception as e:
        logger.error(f"Ranking error: {e}")
        state["error"] = str(e)
        return state


async def roadmap_generation_node(state: AgenticState) -> AgenticState:
    """
    Agent 5: Generate personalized learning roadmap.
    """
    try:
        logger.info("Roadmap Generation Node")

        # Format skill gaps
        skills_str = "\n".join(
            [
                f"- {sg['skill_name']} (Priority {sg['priority']}, {sg['estimated_hours']}h)"  # noqa: E501
                for sg in state["skill_gaps"]
            ]
        )

        # Format available resources
        resources_str = ""
        if state.get("ranked_resources"):
            resources_str = "Available Resources:\n"
            for skill, resources in state["ranked_resources"].items():
                resources_str += f"\nFor {skill}:\n"
                for res in resources:
                    meta = res.get("metadata", {})
                    resources_str += f"- {meta.get('title')} ({meta.get('url')})\n"

        prompt = f"""Create a personalized learning roadmap for: {state['target_role']}

Skill Gaps (in priority order):
{skills_str}

{resources_str}

Total Estimated Hours: {state.get('total_estimated_hours', 0)}

Generate a week-by-week plan:
- Assume 10 hours/week study time
- Order skills by INDUSTRY STANDARD progression (Foundational -> Core -> Advanced)
- Include milestones
- Mix theory and practice
- Assign specific resources from the provided list to each week where relevant
- AVOID REDUNDANCY: Do not repeat the same topic or resource across multiple weeks unless it's a distinct advanced module.

Return JSON: {{
  "total_weeks": 20,
  "weekly_plan": [
    {{
      "week": 1,
      "skills": ["Python basics"],
      "milestones": ["Complete basic syntax"],
      "estimated_hours": 10,
      "focus": "...",
      "resources": [
        {{"title": "Resource Title", "url": "http://..."}}
      ]
    }}
  ],
  "key_milestones": [
    {{"week": 4, "milestone": "Build first project"}}
  ]
}}

IMPORTANT: 
1. Return ONLY valid JSON.
2. Escape all quotes within strings (e.g., "search for \"python\"").
3. Do not use trailing commas.
4. Keep descriptions concise.
5. Ensure all lists and objects are properly closed.
6. Do not include any text outside the JSON block."""

        roadmap = await llm_service.generate_json(prompt)

        state["learning_path"] = roadmap
        state["current_step"] = "roadmap_complete"

        logger.info(f"Generated {roadmap.get('total_weeks', 0)}-week roadmap")
        return state

    except Exception as e:
        logger.error(f"Roadmap generation error: {e}")
        state["error"] = str(e)
        return state


def create_agent_graph():
    """Create and compile the LangGraph workflow."""
    workflow = StateGraph(AgenticState)

    # Add nodes
    workflow.add_node("query_understanding", query_understanding_node)
    workflow.add_node("skill_gap_analysis", skill_gap_analysis_node)
    workflow.add_node("retrieval", retrieval_node)
    workflow.add_node("web_search", web_search_node)
    workflow.add_node("validation", validation_node)
    workflow.add_node("ranking", ranking_node)
    workflow.add_node("roadmap_generation", roadmap_generation_node)

    # Set entry point
    workflow.set_entry_point("query_understanding")

    # Add edges (sequential flow)
    workflow.add_edge("query_understanding", "skill_gap_analysis")
    workflow.add_edge("skill_gap_analysis", "retrieval")
    workflow.add_edge("retrieval", "web_search")
    workflow.add_edge("web_search", "validation")
    workflow.add_edge("validation", "ranking")
    workflow.add_edge("ranking", "roadmap_generation")
    workflow.add_edge("roadmap_generation", END)

    # Compile graph
    app = workflow.compile()

    logger.info("LangGraph agent workflow compiled")
    return app


# Create and export the compiled graph
agent_graph = create_agent_graph()


async def run_agent_workflow(
    user_id: int, 
    target_role: str, 
    user_skills: list[dict], 
    user_query: str = "",
    missing_skills: list[str] = None
) -> dict:
    """
    Run the complete agent workflow.

    Args:
        user_id: User ID
        target_role: Target job role
        user_skills: List of current user skills
        user_query: Optional user query
        missing_skills: Optional list of explicitly missing skills

    Returns:
        Final state with learning path
    """
    try:
        initial_state = {
            "user_id": user_id,
            "user_query": user_query or f"Help me become a {target_role}",
            "target_role": target_role,
            "user_skills": user_skills,
            "missing_skills": missing_skills or [],
            "skill_gaps": [],
            "retrieved_resources": [],
            "ranked_resources": {},
            "learning_path": {},
            "current_step": "start",
        }

        logger.info(f"Running agent workflow for user {user_id}, role: {target_role}")

        # Run the workflow
        final_state = await agent_graph.ainvoke(initial_state)

        logger.info(f"Workflow complete: {final_state.get('current_step')}")
        return final_state

    except Exception as e:
        logger.error(f"Agent workflow error: {e}")
        raise
