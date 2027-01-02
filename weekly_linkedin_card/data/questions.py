from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    id: str
    topic: str
    question: str
    answer: str
    takeaway: str
    steps: tuple[str, ...]
    example: str
    code: str = ""


TOPIC_LABELS = {
    "Dimensional modeling": "DATA MODELING",
    "Statistical pitfalls": "STATISTICS",
    "Semantic models": "SEMANTIC LAYER",
}

TOPIC_DEFINITIONS = {
    "SQL": (
        "WHAT IS SQL?",
        "A language for querying and transforming data in relational databases.",
    ),
    "Dimensional modeling": (
        "WHAT IS DIMENSIONAL MODELING?",
        "A way to organize facts and dimensions around business processes.",
    ),
    "DAX": (
        "WHAT IS DAX?",
        "An expression language for calculations in Power BI semantic models.",
    ),
    "Data quality": (
        "WHAT IS DATA QUALITY?",
        "How well data is fit for its intended use, including accuracy and completeness.",
    ),
    "Statistical pitfalls": (
        "WHAT IS A STATISTICAL PITFALL?",
        "A way summaries or comparisons can mislead when data shape and context are ignored.",
    ),
    "Semantic models": (
        "WHAT IS A SEMANTIC LAYER?",
        "A business representation of corporate data that translates complex data schemas into user-friendly terms (like 'Revenue' or 'Active Customers'), providing a single source of truth across all BI tools.",
    ),
    "KPI design": (
        "WHAT IS KPI DESIGN?",
        "Defining an indicator, target, and context for a business objective.",
    ),
    "Data warehousing": (
        "WHAT IS A DATA WAREHOUSE?",
        "An integrated store of historical data designed for consistent analysis.",
    ),
}


def topic_label(topic: str) -> str:
    return TOPIC_LABELS.get(topic, topic.upper())


def topic_definition(topic: str) -> tuple[str, str]:
    try:
        return TOPIC_DEFINITIONS[topic]
    except KeyError as error:
        raise ValueError(f"No key definition configured for topic {topic!r}.") from error


QUESTIONS = (
    Question(
        id="sql-window-functions",
        topic="SQL",
        question="When would you use a window function instead of GROUP BY?",
        answer=(
            "Use a window function when each result row must stay visible while "
            "you calculate a value across related rows, such as a running total "
            "or rank. GROUP BY collapses rows into one row per group."
        ),
        takeaway="Keep detail rows with OVER(); aggregate rows with GROUP BY.",
        steps=(
            "A window function evaluates related rows without removing the current row.",
            "Use PARTITION BY to define groups and ORDER BY to define sequence inside OVER(...).",
            "Choose GROUP BY when the result should collapse to one row per group.",
        ),
        example=(
            "For daily sales, keep each order visible and calculate a running total "
            "by date. A monthly summary can then use GROUP BY when row-level detail "
            "is no longer needed."
        ),
        code=(
            "SELECT order_date, amount,\n"
            "  SUM(amount) OVER (ORDER BY order_date) AS running_total\n"
            "FROM sales;"
        ),
    ),
    Question(
        id="star-schema-grain",
        topic="Dimensional modeling",
        question="What should you define before building a fact table?",
        answer=(
            "Define its grain: the exact event represented by one row. "
            "Then choose measures and keys that match that event. A clear grain "
            "prevents accidental double-counting when dimensions are joined."
        ),
        takeaway="One fact row should have one clearly stated meaning.",
        steps=(
            "Write one sentence describing exactly what a fact row represents.",
            "Choose measures and dimension keys that are valid at that same level.",
            "Test joins for duplicate keys that could multiply fact rows.",
        ),
        example=(
            "If one row represents an order line, sales amount belongs at order-line "
            "grain; joining a customer table should not create extra order lines."
        ),
    ),
    Question(
        id="dax-filter-context",
        topic="DAX",
        question="Why can the same DAX measure return different values?",
        answer=(
            "A measure is evaluated in the current filter context. Slicers, "
            "visual rows, relationships, and CALCULATE can change which rows "
            "are included, so the same measure may correctly vary by visual cell."
        ),
        takeaway="When a result surprises you, inspect the active filters and relationships.",
        steps=(
            "A measure is evaluated for the current visual cell, not in isolation.",
            "Slicers, row and column fields, and model relationships shape that cell's filters.",
            "CALCULATE can add, remove, or change filters before the measure is evaluated.",
        ),
        example=(
            "In a matrix by region and month, a sales measure is recalculated for "
            "each region-month combination and for the filters selected on the page."
        ),
    ),
    Question(
        id="data-quality-keys",
        topic="Data quality",
        question="What is a practical first check for a dimension table?",
        answer=(
            "Check that its key is non-null and unique at the intended grain. "
            "Duplicate dimension keys can multiply fact rows in joins and inflate "
            "measures, even when the source totals looked correct."
        ),
        takeaway="Test key uniqueness before trusting downstream totals.",
        steps=(
            "Confirm the intended grain and identify the dimension's key.",
            "Check that every key is populated and occurs only once.",
            "Investigate duplicates before joining facts, because they can multiply matches.",
        ),
        example=(
            "Before joining orders to customers, verify that each customer key maps "
            "to one active customer row for the chosen model design."
        ),
    ),
    Question(
        id="average-vs-median",
        topic="Statistical pitfalls",
        question="When can an average hide an important pattern?",
        answer=(
            "When values are skewed or contain extreme observations, the mean "
            "can move far from what a typical case looks like. Compare it with "
            "the median and show the distribution before choosing a summary."
        ),
        takeaway="Choose a summary that matches the shape of the data and the decision.",
        steps=(
            "Inspect the distribution and look for skew or extreme observations.",
            "Compare the mean with the median; a large gap can signal that the mean "
            "does not represent a typical case.",
            "Show spread or segments when a single summary would hide useful variation.",
        ),
        example=(
            "A few very large transaction values can pull up average order value; "
            "the median helps describe a more typical order."
        ),
    ),
    Question(
        id="semantic-layer",
        topic="Semantic models",
        question="What problem does a shared semantic layer solve?",
        answer=(
            "It centralizes business definitions, relationships, and reusable "
            "measures so reports use consistent logic. It does not replace data "
            "quality checks or clear ownership of those definitions."
        ),
        takeaway="Define a metric once, document it, and reuse it consistently.",
        steps=(
            "Centralize agreed business definitions, relationships, and reusable measures.",
            "Expose those definitions consistently to reports and analysts.",
            "Assign ownership and validate the underlying data; a semantic layer "
            "does not replace either.",
        ),
        example=(
            "If teams share one documented definition of 'active customer', their "
            "dashboards can use the same inclusion rules instead of recreating them."
        ),
    ),
    Question(
        id="executive-kpi",
        topic="KPI design",
        question="What makes a KPI useful to an executive?",
        answer=(
            "It connects a clear business outcome to an owner, a time period, "
            "and a decision. Show the target and trend alongside the number, "
            "and make the definition easy to find."
        ),
        takeaway="A KPI should make the next decision clearer, not just fill a chart.",
        steps=(
            "Tie the metric to a specific business outcome and decision.",
            "State the owner, population, time window, and calculation clearly.",
            "Show target and trend so a viewer can tell whether action is needed.",
        ),
        example=(
            "A service-level KPI is more useful with its target, reporting period, "
            "and accountable owner than as an unexplained percentage."
        ),
    ),
    Question(
        id="slowly-changing-dimension",
        topic="Data warehousing",
        question="When is a Type 2 slowly changing dimension useful?",
        answer=(
            "Use Type 2 when analysis must preserve historical attribute values, "
            "such as the region a customer belonged to at the time of a sale. "
            "New versions receive new keys and effective dates."
        ),
        takeaway="Choose Type 2 when past facts must keep their historical context.",
        steps=(
            "Use Type 2 when a changed attribute must not rewrite historical reporting.",
            "Insert a new dimension version with a new surrogate key and effective dates.",
            "Associate each fact with the version that was valid when the event occurred.",
        ),
        example=(
            "A sale can remain attributed to the customer's region at sale time, "
            "even after the customer later moves."
        ),
    ),
    Question(
        id="pipeline-reconciliation",
        topic="Data quality",
        question="How can you catch missing data in a refresh pipeline?",
        answer=(
            "Reconcile meaningful counts or totals between source and target "
            "for the same time window, and alert on unexpected gaps. A successful "
            "job status alone does not prove that all expected records arrived."
        ),
        takeaway="Validate the data outcome, not only the job status.",
        steps=(
            "Choose a source-to-target count or total that reflects expected completeness.",
            "Compare the same time window and apply equivalent filters on both sides.",
            "Set a threshold and investigate gaps instead of treating a successful "
            "job run as proof of complete data.",
        ),
        example=(
            "After a daily sales refresh, compare source and warehouse order counts "
            "for that business date and flag unexpected differences."
        ),
    ),
)
