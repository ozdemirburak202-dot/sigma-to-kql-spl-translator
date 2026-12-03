from translator import translate_rule


def test_translate_kql_and_spl() -> None:
    rule = {"title": "Test", "match": {"process": "cmd.exe", "extra_field": "val"}}
    kql_res = translate_rule(rule, "kql")
    spl_res = translate_rule(rule, "spl")

    assert "InitiatingProcessFileName" in kql_res["query"]
    assert "process_name=" in spl_res["query"]
    assert "extra_field" in kql_res["unmapped_fields"]
