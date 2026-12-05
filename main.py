from dataclasses import dataclass
from typing import List, Optional

from drafter import *


# -----------------------------
# Website information
# -----------------------------

set_website_title("Stormwater Solutions")
set_site_information(
    author="Your Name",
    description=(
        "An educational calculator that estimates property stormwater "
        "runoff and compares sustainable drainage solutions."
    ),
    sources=(
        "Drafter documentation; Time and Date climate information; "
        "U.S. Environmental Protection Agency information about rain "
        "gardens, permeable pavement, and green roofs. Costs and runoff "
        "reduction percentages in this beginner version are illustrative."
    ),
    planning="See the planning document and website mock-up in the repository.",
    links=[
        "https://drafter-edu.github.io/drafter/",
        "https://www.timeanddate.com/weather/@5183803/climate",
        "https://www.epa.gov/soakuptherain/soak-rain-rain-gardens",
        "https://www.epa.gov/soakuptherain/soak-rain-permeable-pavement",
        "https://www.epa.gov/soakuptherain/soak-rain-green-roofs"
    ]
)


# -----------------------------
# Data classes
# -----------------------------

@dataclass
class Solution:
    """Store the information for one stormwater management solution."""
    name: str
    cost: float
    reduction: float
    description: str
    environmental_benefit: str
    learn_more_url: str


@dataclass
class State:
    """Store information that is shared between website routes."""
    property_area: float
    rainfall: float
    surface_type: str
    budget: float
    urban_environment: str
    runoff_volume: float
    solutions: List[Solution]
    saved_solutions: List[Solution]
    message: str


# -----------------------------
# Example data and constants
# -----------------------------

GALLONS_PER_CUBIC_FOOT = 7.48052

# These coefficients are simplified examples for a class project.
# They are not site-specific engineering values.
RUNOFF_COEFFICIENTS = {
    "Concrete": 0.90,
    "Asphalt": 0.85,
    "Roof": 0.95,
    "Grass": 0.20,
    "Soil": 0.30
}

RAINFALL_AVERAGE_URL = (
    "https://www.timeanddate.com/weather/@5183803/climate"
)


def make_solutions() -> List[Solution]:
    """Create the example database of drainage solutions."""
    return [
        Solution(
            "Rain Garden",
            800.0,
            40.0,
            "A shallow planted area that collects runoff from roofs, "
            "driveways, and other hard surfaces. Water slowly soaks "
            "through the soil instead of flowing directly into drains.",
            "Native plants can provide food and shelter for pollinators. "
            "The soil and plant roots can also trap some pollutants "
            "before the water moves into the ground.",
            "https://www.epa.gov/soakuptherain/soak-rain-rain-gardens"
        ),
        Solution(
            "Permeable Pavement",
            1200.0,
            55.0,
            "A type of pavement with spaces that allow rainwater to pass "
            "through into a layer of stone underneath. It can be used "
            "for places such as walkways, patios, and some driveways.",
            "It reduces water collecting on paved surfaces and can help "
            "rainwater soak into the ground. This can reduce runoff "
            "flowing into storm drains.",
            "https://www.epa.gov/soakuptherain/soak-rain-permeable-pavement"
        ),
        Solution(
            "Green Roof",
            2000.0,
            30.0,
            "A roof system with plants and a growing layer installed "
            "above a building's regular roof. It holds some rainfall "
            "and releases the remaining water more slowly.",
            "Plants can create habitat for insects and birds. A green "
            "roof can also lower roof temperatures, provide insulation, "
            "and reduce the amount of rainwater leaving the roof at once.",
            "https://www.epa.gov/soakuptherain/soak-rain-green-roofs"
        )
    ]


def calculate_runoff(area: float, rainfall: float,
                     surface_type: str) -> float:
    """Estimate runoff volume in gallons for one surface type."""
    coefficient = RUNOFF_COEFFICIENTS[surface_type]
    rainfall_feet = rainfall / 12
    runoff_cubic_feet = area * rainfall_feet * coefficient
    return runoff_cubic_feet * GALLONS_PER_CUBIC_FOOT


def get_affordable_solutions(solutions: List[Solution],
                             budget: float) -> List[Solution]:
    """Return only solutions with an estimated cost within the budget."""
    affordable = []
    for solution in solutions:
        if solution.cost <= budget:
            affordable.append(solution)
    return affordable


def get_match_score(solution: Solution,
                    urban_environment: str) -> float:
    """
    Give each option a simple comparison score.

    Runoff reduction is part of the score. The urban setting adds a
    small preference for options that may fit that setting well.
    This is a class-project guide, not an engineering assessment.
    """
    score = solution.reduction

    if urban_environment == "Yes":
        if solution.name == "Permeable Pavement":
            score += 20
        elif solution.name == "Green Roof":
            score += 15
        elif solution.name == "Rain Garden":
            score += 5
    else:
        if solution.name == "Rain Garden":
            score += 20
        elif solution.name == "Permeable Pavement":
            score += 5

    return score


def rank_solutions(solutions: List[Solution],
                   urban_environment: str) -> List[Solution]:
    """Return affordable solutions from the strongest match to lowest."""
    ranked = []

    # Make a separate list so the original solution database stays intact.
    for solution in solutions:
        ranked.append(solution)

    # Simple selection sort keeps the ranking logic beginner-friendly.
    for i in range(len(ranked)):
        best_index = i
        for j in range(i + 1, len(ranked)):
            if get_match_score(
                ranked[j], urban_environment
            ) > get_match_score(ranked[best_index], urban_environment):
                best_index = j

        ranked[i], ranked[best_index] = ranked[best_index], ranked[i]

    return ranked


def find_solution(solutions: List[Solution],
                  solution_name: str) -> Optional[Solution]:
    """Find a solution by name; return None when no match is found."""
    for solution in solutions:
        if solution.name == solution_name:
            return solution
    return None


# -----------------------------
# Routes
# -----------------------------

@route
def index(state: State) -> Page:
    """Show the homepage and links to the main website sections."""
    return Page(state, [
        Header("Stormwater Solutions"),
        "Calculate estimated runoff from your property.",
        "Then compare practical ways to reduce that runoff.",
        "The calculator uses your budget and whether you live in an "
        "urban environment to help rank the options.",
        Header("Get Started", 2),
        Button("Open the Runoff Calculator", "calculator"),
        Button("Compare Drainage Solutions", "compare_solutions"),
        Button("View Saved Solutions", "saved_plans"),
        Button("Learn About Stormwater", "learn"),
        Button("About This Website", "about")
    ])


@route
def calculator(state: State) -> Page:
    """Show the form for entering property and budget information."""
    return Page(state, [
        Header("Stormwater Runoff Calculator"),
        "For this first version, choose one main surface type.",
        "Property area (square feet):",
        TextBox("area", state.property_area, kind="number"),
        "Rainfall (inches):",
        TextBox("rainfall", state.rainfall, kind="number"),
        "You can use local climate averages instead of researching "
        "rainfall on your own:",
        Link("View local rainfall averages", RAINFALL_AVERAGE_URL),
        "Main surface type:",
        SelectBox(
            "surface",
            ["Concrete", "Asphalt", "Roof", "Grass", "Soil"],
            state.surface_type
        ),
        "Do you live in an urban environment?",
        SelectBox(
            "urban_environment",
            ["No", "Yes"],
            state.urban_environment
        ),
        "Urban areas often have more buildings and paved surfaces, "
        "so available space can affect which solution is practical.",
        "Maximum budget for a solution ($):",
        TextBox("budget", state.budget, kind="number"),
        Button("Calculate Runoff", "calculate_runoff_route"),
        Button("Back Home", "index")
    ])


@route
def calculate_runoff_route(state: State, area: float,
                            rainfall: float, surface: str,
                            urban_environment: str,
                            budget: float) -> Page:
    """Validate the inputs, update state, and calculate runoff."""
    if area <= 0:
        state.message = "Property area must be greater than zero."
        return Page(state, [
            Header("Input Error"),
            state.message,
            Button("Return to Calculator", "calculator")
        ])

    if rainfall < 0:
        state.message = "Rainfall cannot be negative."
        return Page(state, [
            Header("Input Error"),
            state.message,
            Button("Return to Calculator", "calculator")
        ])

    if budget < 0:
        state.message = "Budget cannot be negative."
        return Page(state, [
            Header("Input Error"),
            state.message,
            Button("Return to Calculator", "calculator")
        ])

    if surface not in RUNOFF_COEFFICIENTS:
        state.message = "Please select a valid surface type."
        return Page(state, [
            Header("Input Error"),
            state.message,
            Button("Return to Calculator", "calculator")
        ])

    if urban_environment not in ["Yes", "No"]:
        state.message = "Please select Yes or No for the urban question."
        return Page(state, [
            Header("Input Error"),
            state.message,
            Button("Return to Calculator", "calculator")
        ])

    state.property_area = area
    state.rainfall = rainfall
    state.surface_type = surface
    state.urban_environment = urban_environment
    state.budget = budget
    state.runoff_volume = calculate_runoff(area, rainfall, surface)
    state.message = "Your runoff estimate is ready."

    return results(state)


@route
def results(state: State) -> Page:
    """Display the runoff estimate and the entered property details."""
    return Page(state, [
        Header("Your Runoff Results"),
        "Property area: " + str(state.property_area) + " square feet",
        "Rainfall: " + str(state.rainfall) + " inches",
        "Surface type: " + state.surface_type,
        "Urban environment: " + state.urban_environment,
        Header(
            str(round(state.runoff_volume, 1)) + " gallons estimated runoff",
            2
        ),
        "This is a simplified estimate, not an engineered drainage design.",
        Button("Compare Solutions Within My Budget", "compare_solutions"),
        Button("Change My Inputs", "calculator"),
        Button("Back Home", "index")
    ])


@route
def compare_solutions(state: State) -> Page:
    """Show affordable options ranked for the user's setting."""
    affordable = get_affordable_solutions(
        state.solutions, state.budget
    )
    ranked = rank_solutions(
        affordable, state.urban_environment
    )

    content = [
        Header("Your Recommended Drainage Solutions"),
        "Your budget: $" + str(round(state.budget, 2)),
        "Urban environment: " + state.urban_environment,
        "Options are ranked using example runoff-reduction values and "
        "a simple urban-setting preference."
    ]

    if len(ranked) == 0:
        content.append("No example solutions fit this budget.")
        content.append("Return to the calculator to change your budget.")
    else:
        best_solution = ranked[0]
        content.append(Header("Best Match: " + best_solution.name, 2))
        content.append(
            "This option ranked first based on the comparison score "
            "and your selected environment."
        )

        for i in range(len(ranked)):
            solution = ranked[i]
            content.append(Header(
                str(i + 1) + ". " + solution.name, 2
            ))
            content.append(
                "Estimated cost: $" + str(round(solution.cost, 2))
            )
            content.append(
                "Estimated runoff reduction: "
                + str(solution.reduction) + "%"
            )
            content.append(solution.description)
            content.append(
                "Environmental benefit: "
                + solution.environmental_benefit
            )
            content.append(Link(
                "Learn more from the EPA",
                solution.learn_more_url
            ))
            content.append(Button(
                "Save " + solution.name,
                "save_solution",
                [("solution_name", solution.name)]
            ))

    content.append(
        "The ranking is a starting point, not a final design decision. "
        "Available space, soil, roof structure, drainage rules, and "
        "installation needs should also be checked."
    )
    content.append(Button("View Saved Solutions", "saved_plans"))
    content.append(Button("Back to Results", "results"))
    content.append(Button("Back Home", "index"))
    return Page(state, content)


@route
def save_solution(state: State, solution_name: str) -> Page:
    """Add a solution to the saved list unless it is already saved."""
    selected = find_solution(state.solutions, solution_name)
    already_saved = find_solution(
        state.saved_solutions, solution_name
    )

    if selected is None:
        state.message = "That solution could not be found."
    elif already_saved is not None:
        state.message = "That solution is already in your saved list."
    else:
        state.saved_solutions.append(selected)
        state.message = solution_name + " was saved."

    return saved_plans(state)


@route
def saved_plans(state: State) -> Page:
    """Display saved solutions by looping through the saved list."""
    content = [
        Header("Your Saved Solutions"),
        state.message
    ]

    if len(state.saved_solutions) == 0:
        content.append("You have not saved any solutions yet.")
    else:
        for solution in state.saved_solutions:
            content.append(Header(solution.name, 2))
            content.append(
                "Estimated cost: $" + str(round(solution.cost, 2))
            )
            content.append(
                "Estimated runoff reduction: "
                + str(solution.reduction) + "%"
            )
            content.append(solution.environmental_benefit)
            content.append(Link(
                "Learn more from the EPA",
                solution.learn_more_url
            ))
            content.append(Button(
                "Remove " + solution.name,
                "remove_solution",
                [("solution_name", solution.name)]
            ))

    content.append(Button("Compare Solutions", "compare_solutions"))
    content.append(Button("Back Home", "index"))
    return Page(state, content)


@route
def remove_solution(state: State, solution_name: str) -> Page:
    """Remove the named solution from the saved-solutions list."""
    remaining_solutions = []

    for solution in state.saved_solutions:
        if solution.name != solution_name:
            remaining_solutions.append(solution)

    state.saved_solutions = remaining_solutions
    state.message = solution_name + " was removed."
    return saved_plans(state)


@route
def about(state: State) -> Page:
    """Explain the purpose and limitations of the website."""
    return Page(state, [
        Header("About This Website"),
        "Stormwater Solutions is an educational project about runoff.",
        "It estimates runoff and compares several sustainable drainage "
        "options using a small collection of example data.",
        "The calculator uses a local climate page as a rainfall reference. "
        "Enter the rainfall amount you want to estimate; the website does "
        "not automatically import weather data.",
        "Costs and performance are examples. Actual results depend on "
        "soil, design, location, maintenance, and other site conditions.",
        Button("Back Home", "index")
    ])


@route
def learn(state: State) -> Page:
    """Explain runoff and introduce the three solutions with EPA links."""
    return Page(state, [
        Header("Learn About Stormwater"),
        Header("Why does runoff happen?", 2),
        "Hard surfaces such as roofs, roads, and parking lots prevent "
        "rainwater from soaking into the ground. The water can flow "
        "into storm drains and nearby waterways.",
        Header("Rain Gardens", 2),
        "Rain gardens are planted areas that collect water and let it "
        "soak into the soil. Their plants can support pollinators, "
        "and the soil can filter some pollutants.",
        Link(
            "EPA: Learn about rain gardens",
            "https://www.epa.gov/soakuptherain/soak-rain-rain-gardens"
        ),
        Header("Permeable Pavement", 2),
        "Permeable pavement allows water to pass through the surface "
        "and into a stone layer below. It can reduce standing water "
        "and the amount of runoff entering storm drains.",
        Link(
            "EPA: Learn about permeable pavement",
            "https://www.epa.gov/soakuptherain/soak-rain-permeable-pavement"
        ),
        Header("Green Roofs", 2),
        "Green roofs add plants and growing material to a roof. They "
        "can hold some rainwater, provide habitat, and help lower "
        "roof temperatures.",
        Link(
            "EPA: Learn about green roofs",
            "https://www.epa.gov/soakuptherain/soak-rain-green-roofs"
        ),
        Button("Compare Solutions", "compare_solutions"),
        Button("Back Home", "index")
    ])


# -----------------------------
# Basic tests for helper functions
# -----------------------------

def test_calculate_runoff() -> None:
    """Check basic expected behavior of the runoff calculation."""
    assert calculate_runoff(1000, 0, "Concrete") == 0
    assert calculate_runoff(1000, 1, "Concrete") > 0


def test_get_affordable_solutions() -> None:
    """Check that the budget filter excludes solutions over budget."""
    example_solutions = make_solutions()
    affordable = get_affordable_solutions(example_solutions, 1000)

    for solution in affordable:
        assert solution.cost <= 1000


def test_rank_solutions() -> None:
    """Check that ranking returns every option and uses the urban setting."""
    example_solutions = make_solutions()
    urban_ranked = rank_solutions(example_solutions, "Yes")
    nonurban_ranked = rank_solutions(example_solutions, "No")

    assert len(urban_ranked) == 3
    assert len(nonurban_ranked) == 3
    assert urban_ranked[0].name == "Permeable Pavement"
    assert nonurban_ranked[0].name == "Rain Garden"


# Run helper tests before starting the website.
test_calculate_runoff()
test_get_affordable_solutions()
test_rank_solutions()


# Start the Drafter website.
start_server(State(
    property_area=1000.0,
    rainfall=1.0,
    surface_type="Concrete",
    budget=1500.0,
    urban_environment="No",
    runoff_volume=0.0,
    solutions=make_solutions(),
    saved_solutions=[],
    message="Welcome! Enter your property information to begin."
))
