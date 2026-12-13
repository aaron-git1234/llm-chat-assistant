def test_format_single_message(llm_module):
    messages = [
        {"role": "user", "content": "Hello"}
    ]

    result = llm_module.format_history(messages)

    expected = [
        {"role": "user", "parts": [{"text": "Hello"}]}
    ]

    assert result == expected


def test_format_multiple_messages(llm_module):
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "model", "content": "Hi there!"},
        {"role": "user", "content": "How are you?"}
    ]

    result = llm_module.format_history(messages)

    expected = [
        {"role": "user", "parts": [{"text": "Hello"}]},
        {"role": "model", "parts": [{"text": "Hi there!"}]},
        {"role": "user", "parts": [{"text": "How are you?"}]}
    ]

    assert result == expected


def test_format_empty_history(llm_module):
    result = llm_module.format_history([])

    assert result == []