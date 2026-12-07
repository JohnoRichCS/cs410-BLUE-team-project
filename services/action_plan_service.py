
def build_action_plan(classification, sources):
    steps = []

    if sources:
        steps.append((
            "review_sources",
            "Review the supporting evidence and trusted sources."
        ))
    else:
        steps.append((
            "find_sources",
            "Look for additional information from a trusted or official source."
        ))

    missing_context = classification.get("missing_context") or []

    for index, item in enumerate(missing_context[:12], start=1):
        description = str(item).strip()

        if description:
            steps.append((
                f"missing_context_{index}",
                f"Verify: {description}"
            ))

    category = str(
        classification.get("category", "")
    ).lower()

    if (
        "education" in category
        or "financial aid" in category
        or "student aid" in category
    ):
        next_step = (
            "Review your school's official policies or contact "
            "the appropriate student services department."
        )

    elif "financ" in category:
        next_step = (
            "Review official financial guidance and confirm "
            "conditions that apply to your situation."
        )

    elif "health" in category:
        next_step = (
            "Verify the information with an authoritative "
            "health source or qualified professional."
        )

    elif "technolog" in category:
        next_step = (
            "Check official technical documentation or "
            "manufacturer information."
        )

    else:
        next_step = (
            "Confirm important information with a reliable "
            "primary or official source before taking action."
        )

    steps.append((
        "official_guidance",
        next_step
    ))

    return steps
