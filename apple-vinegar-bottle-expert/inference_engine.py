class ForwardChainingEngine:

    def __init__(self, rules):
        self.rules = rules

    def match_conditions(self, facts, conditions):
        matched = []

        for key, expected_value in conditions.items():

            actual_value = facts.get(key)

            if actual_value == expected_value:
                matched.append({
                    "fact": key,
                    "value": actual_value
                })
            else:
                return False, matched

        return True, matched

    def diagnose(self, facts):

        results = []

        for rule in self.rules:

            matched, evidence = self.match_conditions(
                facts,
                rule["conditions"]
            )

            if matched:

                results.append({
                    "rule_id": rule["id"],
                    "fault": rule["name"],
                    "fault_ar": rule["name_ar"],
                    "station": rule["station"],
                    "severity": rule["severity"],
                    "evidence": evidence,
                    "causes": rule["causes"],
                    "recommendation": rule["recommendation"]
                })

        return results