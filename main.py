from bakery import assert_equal
from drafter import *
from dataclasses import dataclass


hide_debug_information()
set_website_title("Stoichiometric Calculator")
set_website_framed(False)
set_site_information(
    author='Will Mullen',
    description='Stoichiometric Calculator: Allows the user to balance a chemical equation and calculate expected yield.',
    sources='https://pubchem.ncbi.nlm.nih.gov/periodic-table/atomic-mass',
    planning=['CS1 Final Project 0_ Pick a Problem.pdf',
              'CS1 Final Project_1_Design = Will Mullen.pdf'],
    links='',
    server=None
)


# ======================== GLOBAL CONSTANTS ========================

ATOMIC_MASSES = {
    "H": 1.008,
    "He": 4.003,
    "Li": 6.94,
    "C": 12.011,
    "N": 14.007,
    "O": 15.999,
    "Na": 22.990,
    "Mg": 24.305,
    "S": 32.06,
    "Cl": 35.45,
    "K": 39.098,
    "Ca": 40.078,
}


'''ADVANCED CODING TECHNIQUES FROM CHATGPT
Sets: ChatGPT used sets as a solution to balance chemical equations. The following explanation is my
understanding of what a set is based on my research using non-AI sources:
    Explanation: A set can store multiple items in one variable. They do not have a defined order
    and thus cannot be referred to by an index or a key. They also do not allow duplicate values
    The reason sets are so perfect for the is_balanced function because it inherently prevents
    the program from checking the same element twice.

Other, smaller uses of advanced coding techniques are explained in 1 or 2 single line comments
above where the technique was used.
'''


# ======================== DATA CLASSES ========================

@dataclass
class Molecule:
    atomic_mass: float
    found_mass: float
    found_moles: float
    symbol: str


@dataclass
class State:
    equation: list[Molecule]
    coefficients: list[int]
    moles: bool
    mass: bool


# ======================== VALIDATION ========================

def valid_formula(formula: str) -> bool:
    """Return True if the formula contains only supported elements
    and properly formatted atom counts."""

    if not formula:
        return False

    i = 0

    while i < len(formula):
        if not formula[i].isupper():
            return False

        symbol = formula[i]
        i += 1

        if i < len(formula) and formula[i].islower():
            symbol += formula[i]
            i += 1

        if symbol not in ATOMIC_MASSES:
            return False

        number = ""

        while i < len(formula) and formula[i].isdigit():
            number += formula[i]
            i += 1

        if number and int(number) <= 0:
            return False

    return True


def valid_number(number: str) -> bool:
    """Return True if a textbox contains a valid positive number."""

    try:
        value = float(number)
        return value > 0
    except (ValueError, TypeError):
        return False


# ======================== PARSE FORMULA ========================

def parse_formula(formula: str) -> dict[str, int]:
    """Convert a chemical formula into a dictionary of element symbols
    and their corresponding atom counts.

    Args:
        formula: A chemical formula represented as a string.

    Returns:
        A dictionary containing each element and its number of atoms.
    """

    if not valid_formula(formula):
        return {}

    elements: dict[str, int] = {}
    i = 0

    while i < len(formula):
        symbol = formula[i]
        i += 1

        if i < len(formula) and formula[i].islower():
            symbol += formula[i]
            i += 1

        number = ""

        while i < len(formula) and formula[i].isdigit():
            number += formula[i]
            i += 1

        if number == "":
            number = "1"

        elements[symbol] = elements.get(symbol, 0) + int(number)

    return elements


assert_equal(parse_formula("H2O"), {"H": 2, "O": 1})
assert_equal(parse_formula("C6H12O6"), {"C": 6, "H": 12, "O": 6})
assert_equal(parse_formula("CH3CH2OH"), {"C": 2, "H": 6, "O": 1})


# ======================== BALANCE CHECK ========================

def is_balanced(formulas: list[dict[str, int]],
                coefficients: list[int],
                elements: set[str]) -> bool:
    """Determine whether a chemical equation is balanced."""

    for element in elements:
        reactants = 0
        products = 0

        for i in range(2):
            reactants += formulas[i].get(element, 0) * coefficients[i]

        for i in range(2, len(formulas)):
            products += formulas[i].get(element, 0) * coefficients[i]

        if reactants != products:
            return False

    return True


assert_equal(
    is_balanced(
        [{"H": 2}, {"O": 2}, {"H": 2, "O": 1}],
        [2, 1, 2],
        {"H", "O"}
    ),
    True
)

assert_equal(
    is_balanced(
        [{"H": 2}, {"O": 2}, {"H": 2, "O": 1}],
        [1, 1, 1],
        {"H", "O"}
    ),
    False
)


# ======================== BALANCE STOICHIOMETRY ========================

def balance_stoichiometry(*molecules: str) -> list[int]:
    """Find coefficients that balance a chemical equation."""

    formulas = [parse_formula(molecule) for molecule in molecules]

    elements = set()

    for formula in formulas:
        for element in formula:
            elements.add(element)

    for a in range(1, 30):
        for b in range(1, 30):
            for c in range(1, 30):

                if len(molecules) == 3:
                    coefficients = [a, b, c]

                    if is_balanced(formulas, coefficients, elements):
                        return coefficients

                else:
                    for d in range(1, 30):
                        coefficients = [a, b, c, d]

                        if is_balanced(formulas, coefficients, elements):
                            return coefficients

    return []


assert_equal(balance_stoichiometry("H2", "O2", "H2O"), [2, 1, 2])
assert_equal(balance_stoichiometry("N2", "H2", "NH3"), [1, 3, 2])
assert_equal(balance_stoichiometry("Fe", "O2", "Fe2O3"), [4, 3, 2])


# ======================== MOLAR MASS ========================

def calculate_molar_mass(formula: str) -> float:
    """Calculate the molar mass of a chemical formula."""

    elements = parse_formula(formula)

    if not elements:
        return 0.0

    total_mass = 0.0

    for element in elements:
        total_mass += ATOMIC_MASSES[element] * elements[element]

    return total_mass


def create_molecule(formula: str) -> Molecule:
    """Create a Molecule instance containing its calculated molar mass."""

    return Molecule(
        calculate_molar_mass(formula),
        0.0,
        0.0,
        formula
    )


assert_equal(calculate_molar_mass("H2O"), 18.015)
assert_equal(calculate_molar_mass("CO2"), 44.009)
assert_equal(create_molecule("H2O"), Molecule(18.015, 0.0, 0.0, "H2O"))


# ======================== INDEX ========================

@route
def index(state: State) -> Page:
    """Display the homepage of the chemistry calculator."""

    return Page(state, [
        Header("Enter your unbalanced reaction: "),
        TextBox("reactant_1", state.equation[0].symbol),
        "+",
        TextBox("reactant_2", state.equation[1].symbol),
        "-->",
        TextBox("product_1", state.equation[2].symbol),
        "+",
        TextBox("product_2", state.equation[3].symbol),
        "\n",
        Button("Balance my Equation!", "balance_equation"),

        Header("Or investigate a molecule: "),
        TextBox("investigate_target", ""),
        Button("Investigate Molecule", "investigate_molecule")
    ])


# ======================== INVESTIGATE MOLECULE ========================

@route
def investigate_molecule(state: State, investigate_target: str) -> Page:
    """Calculate and display the molar mass and elemental composition
    of a user-provided chemical formula."""

    if not valid_formula(investigate_target):
        return Page(state, [
            Header("Invalid Chemical Formula"),
            "Please enter a valid chemical formula using supported "
            "element symbols and positive atom counts.",
            "Examples: H2O, CO2, C6H12O6",
            Button("Go Back", "index")
        ])

    elements = parse_formula(investigate_target)
    targetweight = calculate_molar_mass(investigate_target)

    percentages = {}

    for element in elements:
        element_mass = ATOMIC_MASSES[element] * elements[element]

        percentages[element] = round(
            (element_mass / targetweight) * 100, 2
        )
        
    element_table = []

    for element in elements:
        element_table.append([
            element,
            elements[element],
            percentages[element]
        ])

    return Page(state, [
        Header("Molecule Investigation"),
        Header("Chemical Formula"),
        investigate_target,

        Header("Molar Mass"),
        round(targetweight, 3),
        "g/mol",

        Header("Element Composition"),
        Table(element_table,["Element","Atom Count","Mass Percent"]),

        "\n",
        Button("Investigate Another Molecule", "index")
    ])


# ======================== BALANCE EQUATION ========================

@route
def balance_equation(state: State,
                     reactant_1: str,
                     reactant_2: str,
                     product_1: str,
                     product_2: str) -> Page:
    """Create Molecule objects for the entered equation and find
    the coefficients needed to balance the reaction."""

    # Validate all required formulas before calculations.
    if not valid_formula(reactant_1):
        return Page(state, [
            Header("Invalid Reactant"),
            "Please enter a valid chemical formula for Reactant 1.",
            Button("Go Back", "index")
        ])

    if not valid_formula(reactant_2):
        return Page(state, [
            Header("Invalid Reactant"),
            "Please enter a valid chemical formula for Reactant 2.",
            Button("Go Back", "index")
        ])

    if not valid_formula(product_1):
        return Page(state, [
            Header("Invalid Product"),
            "Please enter a valid chemical formula for Product 1.",
            Button("Go Back", "index")
        ])

    if product_2 and not valid_formula(product_2):
        return Page(state, [
            Header("Invalid Product"),
            "Please enter a valid chemical formula for Product 2.",
            Button("Go Back", "index")
        ])

    state.equation = [
        create_molecule(reactant_1),
        create_molecule(reactant_2),
        create_molecule(product_1)
    ]

    if product_2:
        state.equation.append(create_molecule(product_2))

    state.coefficients = balance_stoichiometry(
        *[molecule.symbol for molecule in state.equation]
    )

    # Protect against equations that could not be balanced.
    if not state.coefficients:
        return Page(state, [
            Header("Could Not Balance Equation"),
            "The calculator could not find coefficients for this equation.",
            "Please check your chemical formulas and try again.",
            Button("Go Back", "index")
        ])

    # Display the equation and calculation options.
    equation_display = [
        Header("Balanced Equation: "),
        str(state.coefficients[0]) + state.equation[0].symbol,
        '+',
        str(state.coefficients[1]) + state.equation[1].symbol,
        '-->',
        str(state.coefficients[2]) + state.equation[2].symbol
    ]

    if len(state.equation) == 4:
        equation_display.extend([
            '+',
            str(state.coefficients[3]) + state.equation[3].symbol
        ])

    equation_display.extend([
        "\n",
        CheckBox("moles_check", state.moles),
        "Moles",
        CheckBox("mass_check", state.mass),
        "Mass (g)",
        "\n",
        SelectBox("chosen_molecule", [
            molecule.symbol for molecule in state.equation
        ]),
        TextBox("given_amount", ""),
        Button("Calculate", "calculate")
    ])

    return Page(state, equation_display)


# ======================== CALCULATE ========================

@route
def calculate(state: State,
              chosen_molecule: str,
              moles_check: bool,
              mass_check: bool,
              given_amount: str) -> Page:
    """Calculate theoretical masses and mole amounts using a
    given amount of a selected molecule."""

    # Validate numerical input.
    try:
        amount = float(given_amount)

        if amount <= 0:
            raise ValueError

    except (ValueError, TypeError):
        return Page(state, [
            Header("Invalid Amount"),
            "Enter a positive numerical amount.",
            Button("Go Back", "new_calculation")
        ])

    if not state.coefficients:
        return Page(state, [
            Header("Equation Error"),
            "The equation must be balanced first.",
            Button("Go Back", "index")
        ])

    if len(state.coefficients) != len(state.equation):
        return Page(state, [
            Header("Equation Error"),
            "The equation data is incomplete.",
            Button("Go Back", "index")
        ])

    chosen = -1
    table = []
    for_select = []

    # Only products can be selected for percent yield.
    for i in range(2, len(state.equation)):
        for_select.append(state.equation[i].symbol)

    state.moles = moles_check
    state.mass = mass_check

    for i, molecule in enumerate(state.equation):
        if chosen_molecule == molecule.symbol:
            chosen = i

    if chosen == -1:
        return Page(state, [
            Header("Invalid Selection"),
            "Please select a molecule from the equation.",
            Button("Go Back", "new_calculation")
        ])

    # Error if both are checked.
    if state.mass and state.moles:
        return Page(state, [
            Header("Don't check both boxes"),
            "Choose either moles or mass, not both.",
            Button("Go Back", "new_calculation")
        ])

    # Error if neither is checked.
    elif not state.mass and not state.moles:
        return Page(state, [
            Header("Missing Unit"),
            "You needed to check a box.",
            Button("Go Back", "new_calculation")
        ])

    # Calculation for given moles.
    elif state.moles and not state.mass:

        for i, molecule in enumerate(state.equation):
            ratio = state.coefficients[i] / state.coefficients[chosen]

            molecule.found_mass = amount * ratio * molecule.atomic_mass
            molecule.found_moles = amount * ratio

            table.append(molecule)

        return Page(state, [
            Header("Results: "),
            Table(table),  # type: ignore[arg-type]
            Header("Calculate Percent Yield"),
            TextBox("actual_product", ""),
            SelectBox("chosen_product", for_select),
            Button("Calculate Yield", "calculate_yield")
        ])

    # Calculation for given mass.
    else:

        given_moles = amount / state.equation[chosen].atomic_mass

        for i, molecule in enumerate(state.equation):
            ratio = state.coefficients[i] / state.coefficients[chosen]

            molecule.found_mass = given_moles * ratio * molecule.atomic_mass
            molecule.found_moles = given_moles * ratio

            table.append(molecule)

        return Page(state, [
            Header("Results: "),
            Table(table),  # type: ignore[arg-type]
            Header("Calculate Percent Yield"),
            TextBox("actual_product", ""),
            SelectBox("chosen_product", for_select),
            Button("Calculate Yield", "calculate_yield")
        ])


# ======================== CALCULATE YIELD ========================

@route
def calculate_yield(state: State,
                    actual_product: str,
                    chosen_product: str) -> Page:
    """Calculate percent yield using the actual product amount
    and theoretical product amount."""

    # Validate numerical input.
    try:
        actual_amount = float(actual_product)

        if actual_amount < 0:
            raise ValueError

    except (ValueError, TypeError):
        return Page(state, [
            Header("Invalid Product Amount"),
            "Please enter a valid non-negative numerical amount.",
            Button("Go Back", "new_calculation")
        ])

    chosen_molecule = None

    for molecule in state.equation:
        if chosen_product == molecule.symbol:
            chosen_molecule = molecule

    if chosen_molecule is None:
        return Page(state, [
            Header("Invalid Product"),
            "Please select a product from the equation.",
            Button("Go Back", "new_calculation")
        ])

    # Prevent division by zero.
    if chosen_molecule.found_mass <= 0:
        return Page(state, [
            Header("Calculation Error"),
            "The theoretical product amount must be greater than zero.",
            Button("Go Back", "new_calculation")
        ])

    percent_yield = (
        actual_amount / chosen_molecule.found_mass
    ) * 100

    return Page(state, [
        Header("Percent Yield: "),
        round(percent_yield, 2),
        "%",
        Button("Restart", "restart"),
        Button("New Calculation", "new_calculation")
    ])


# ======================== NEW CALCULATION ========================

@route
def new_calculation(state: State) -> Page:
    """Reset calculation settings and return to the equation page."""

    state.moles = False
    state.mass = False

    return balance_equation(
        state,
        state.equation[0].symbol,
        state.equation[1].symbol,
        state.equation[2].symbol,
        state.equation[3].symbol if len(state.equation) == 4 else ""
    )


# ======================== RESTART ========================

@route
def restart(state: State) -> Page:
    """Reset the application state and return to the homepage."""

    # Empty placeholder molecules instead of trying to calculate
    # the molar mass of an empty formula.
    state.equation = [
        Molecule(0.0, 0.0, 0.0, ""),
        Molecule(0.0, 0.0, 0.0, ""),
        Molecule(0.0, 0.0, 0.0, ""),
        Molecule(0.0, 0.0, 0.0, "")
    ]

    state.coefficients = []
    state.moles = False
    state.mass = False

    return index(state)


# ======================== START SERVER ========================

start_server(
    State(
        equation=[
            create_molecule("H2"),
            create_molecule("O2"),
            create_molecule("H2O"),
            Molecule(0.0, 0.0, 0.0, "")
        ],
        coefficients=[],
        moles=False,
        mass=False,
    )
)


# ======================== ROUTE UNIT TESTS ========================

# INDEX
test_state = State(
    [
        create_molecule("H2"),
        create_molecule("O2"),
        create_molecule("H2O"),
        Molecule(0.0, 0.0, 0.0, "")
    ],
    [],
    False,
    False
)

assert_equal(isinstance(index(test_state), Page), True)


# VALID FORMULA
assert_equal(valid_formula("H2O"), True)
assert_equal(valid_formula("C6H12O6"), True)
assert_equal(valid_formula("Xx5"), False)
assert_equal(valid_formula("H2O!"), False)
assert_equal(valid_formula(""), False)
assert_equal(valid_formula("H0"), False)


# INVESTIGATE MOLECULE
test_state = State(
    [
        create_molecule("H2"),
        create_molecule("O2"),
        create_molecule("H2O"),
        Molecule(0.0, 0.0, 0.0, "")
    ],
    [],
    False,
    False
)

assert_equal(
    isinstance(investigate_molecule(test_state, "H2O"), Page),
    True
)


# BALANCE EQUATION
test_state = State(
    [
        Molecule(0.0, 0.0, 0.0, ""),
        Molecule(0.0, 0.0, 0.0, ""),
        Molecule(0.0, 0.0, 0.0, ""),
        Molecule(0.0, 0.0, 0.0, "")
    ],
    [],
    False,
    False
)

balance_stoichiometry_page = balance_equation(
    test_state, "H2", "O2", "H2O", ""
)

assert_equal(test_state.coefficients, [2, 1, 2])


# CALCULATE
test_state = State(
    [
        create_molecule("H2"),
        create_molecule("O2"),
        create_molecule("H2O")
    ],
    [2, 1, 2],
    True,
    False
)

calculate_page = calculate(test_state, "H2", True, False, "2")
assert_equal(test_state.equation[2].found_moles, 2.0)


# CALCULATE YIELD
test_state = State(
    [
        create_molecule("H2"),
        create_molecule("O2"),
        Molecule(18.015, 36.03, 2.0, "H2O")
    ],
    [2, 1, 2],
    True,
    False
)

assert_equal(
    isinstance(calculate_yield(test_state, "18.015", "H2O"), Page),
    True
)


# NEW CALCULATION
test_state = State(
    [
        create_molecule("H2"),
        create_molecule("O2"),
        create_molecule("H2O")
    ],
    [2, 1, 2],
    True,
    True
)

new_calculation_page = new_calculation(test_state)

assert_equal((test_state.moles, test_state.mass), (False, False))


# RESTART
test_state = State(
    [
        create_molecule("H2"),
        create_molecule("O2"),
        create_molecule("H2O")
    ],
    [2, 1, 2],
    True,
    True
)

restart_page = restart(test_state)

assert_equal((test_state.coefficients, test_state.moles, test_state.mass),
             ([], False, False))
