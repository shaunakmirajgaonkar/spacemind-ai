"""
Mission scheduling: given a limited resource (e.g. fuel budget, ground
station contact time), allocates it across competing mission tasks to
maximize total priority-weighted coverage. Reused proven LP pattern from
DisasterMind AI / DecisionMind AI / ClimateVision AI.
"""
import pulp


def allocate_mission_resources(tasks: dict, total_available: float, resource_name: str = "units") -> dict:
    """tasks: {task_name: {"priority": float, "min_need": float, "max_need": float}}"""
    prob = pulp.LpProblem("mission_resource_allocation", pulp.LpMaximize)
    alloc_vars = {name: pulp.LpVariable(name, lowBound=spec.get("min_need", 0), upBound=spec.get("max_need", None))
                  for name, spec in tasks.items()}

    prob += pulp.lpSum(spec["priority"] * alloc_vars[name] for name, spec in tasks.items())
    prob += pulp.lpSum(alloc_vars[name] for name in tasks) <= total_available, "total_resource_cap"

    solver = pulp.PULP_CBC_CMD(msg=False)
    prob.solve(solver)

    status = pulp.LpStatus[prob.status]
    allocation = {name: round(v.varValue, 3) if v.varValue is not None else None for name, v in alloc_vars.items()}
    total_allocated = sum(v for v in allocation.values() if v is not None)
    objective_value = pulp.value(prob.objective)

    return {
        "status": status, "resource_name": resource_name, "allocation": allocation,
        "total_allocated": round(total_allocated, 3), "total_available": total_available,
        "resource_exhausted": round(total_allocated, 3) >= round(total_available, 3) - 1e-6,
        "objective_value": round(objective_value, 4) if objective_value is not None else None,
    }
