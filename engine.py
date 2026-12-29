
class RelayEngine:
    #엔진의 최초 상태 정의 
    def __init__(self, total_budget):
        self._check_amount(total_budget)
        self.total_budget = total_budget
        self.projects = {}

    
    def rename_project(self, old_name, new_name):
        if not new_name.strip():
            raise ValueError("Invalid project name")

        if new_name in self.projects:
            raise ValueError("Project already exists")

        self.projects[new_name] = self.projects.pop(old_name)

    def delete_project(self, name):
        project = self.projects[name]

        if project["used"] > 0:
            raise ValueError("Cannot delete a project with consumed resources")

        released = project["allocated"]

        del self.projects[name]

        return released

#입력값 검증 
    @staticmethod
    def _check_amount(amount):
        if type(amount) is not int or amount <= 0:
            raise ValueError("Amount must be a positive integer")
#프로젝트 생성
    def create_project(self, name):
        if not name.strip():
            raise ValueError("Project name cannot be empty")

        if name in self.projects:
            raise ValueError("Project already exists")

        self.projects[name] = {
            "allocated": 0,
            "used": 0
        }
#잔여 자원 계산
    def get_unallocated(self):
        allocated = sum(
            p["allocated"]
            for p in self.projects.values()
        )
        return self.total_budget - allocated

    def get_remaining(self, name):
        project = self.projects[name]
        return project["allocated"] - project["used"]
#자원 할당
    def allocate(self, name, amount):
        self._check_amount(amount)
        project = self.projects[name]

        if amount > self.get_unallocated():
            raise ValueError("Insufficient unallocated budget")

        project["allocated"] += amount
#자원 소비
    def consume(self, name, amount):
        self._check_amount(amount)

        if amount > self.get_remaining(name):
            raise ValueError("Insufficient project budget")

        self.projects[name]["used"] += amount
#자원 반환 및 이동
    #사용하지 않은 자원->미할당 자원 처리
    def release(self, name, amount):
        self._check_amount(amount)

        if amount > self.get_remaining(name):
            raise ValueError("Cannot release consumed resources")

        self.projects[name]["allocated"] -= amount
    #자원 할당 유동성: 한 프로젝트->다른 프로젝트
    def transfer(self, source, target, amount):
        self._check_amount(amount)

        if source == target:
            raise ValueError("Projects must be different")

        source_project = self.projects[source]
        target_project = self.projects[target]

        if amount > self.get_remaining(source):
            raise ValueError("Insufficient transferable budget")

        source_project["allocated"] -= amount
        target_project["allocated"] += amount
#할당 후 상태 조회
    def get_status(self):
        consumed = sum(
            p["used"] for p in self.projects.values()
        )

        remaining = sum(
            p["allocated"] - p["used"]
            for p in self.projects.values()
        )

        return {
            "total": self.total_budget,
            "consumed": consumed,
            "reserved": remaining,
            "unallocated": self.get_unallocated()
        }

    def validate(self):
        status = self.get_status()

        return (
            all(
                0 <= p["used"] <= p["allocated"]
                for p in self.projects.values()
            )
            and status["unallocated"] >= 0
            and status["total"] == (
                status["consumed"]
                + status["reserved"]
                + status["unallocated"]
            )
        )
