
class AutoAllocator:

    def __init__(self, engine):
        self.engine = engine

    def calculate_scores(self, profiles):
        scores = {}

        for name, profile in profiles.items():
            priority = profile["priority"]
            demand = profile["demand"]

            if name not in self.engine.projects:
                raise ValueError("Unknown project")

            if type(priority) is not int or not 1 <= priority <= 5:
                raise ValueError("Invalid priority")

            if type(demand) is not int or not 0 <= demand <= 10:
                raise ValueError("Invalid demand")

            scores[name] = priority * demand

        return scores

    def create_plan(self, profiles, reserve=10):
        if type(reserve) is not int or reserve < 0:
            raise ValueError("Invalid reserve")

        available = self.engine.get_unallocated()
        budget = max(0, available - reserve)

        scores = self.calculate_scores(profiles)
        total_score = sum(scores.values())

        if total_score == 0:
            return {name: 0 for name in scores}

        plan = {
            name: budget * score // total_score
            for name, score in scores.items()
        }

        remaining = budget - sum(plan.values())

        ranked = sorted(
            scores,
            key=lambda name: budget * scores[name] % total_score,
            reverse=True
        )

        for name in ranked[:remaining]:
            plan[name] += 1

        return plan

    def execute_plan(self, plan):
        for name, amount in plan.items():
            if name not in self.engine.projects:
                raise ValueError("Unknown project")

            if type(amount) is not int or amount < 0:
                raise ValueError("Invalid allocation")

        if sum(plan.values()) > self.engine.get_unallocated():
            raise ValueError("Insufficient budget")

        for name, amount in plan.items():
            if amount > 0:
                self.engine.allocate(name, amount)

        return self.engine.get_status()
