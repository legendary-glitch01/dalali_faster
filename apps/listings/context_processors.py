from .filters import BUDGET_STEPS, CATEGORY_META, REGIONS


def listing_categories(request):
    """Categories, budget ladders and regions for every template (nav, search bars, forms)."""
    return {
        'df_categories': list(CATEGORY_META.values()),
        'df_budget_steps': BUDGET_STEPS,
        'df_regions': REGIONS,
    }
