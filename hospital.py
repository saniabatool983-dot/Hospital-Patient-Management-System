"""Hospital logic: uses data structures and algorithms in a real-world application."""
import json
import os

from dsa import AVLTree, Queue, Stack, binary_search, linear_search, merge_sort


class Hospital:
    def __init__(self, data_file="data.json"):
        self.data_file = data_file
        self.records = AVLTree()        # all patients
        self.emergency = Queue()        # emergency queue (highest priority)
        self.normal = Queue()           # normal queue
        self.undo_stack = Stack()       # undo history
        self.treated = []               # patients already seen by the doctor
        self.next_id = 101
        self.load()

    # ---------- actions ----------
    def register(self, name, age, disease, priority):
        name, disease = str(name).strip(), str(disease).strip()
        if not name or not disease:
            raise ValueError("Name and condition are required")
        try:
            age = int(age)
        except (TypeError, ValueError):
            raise ValueError("Age must be a number")
        if not 0 <= age <= 120:
            raise ValueError("Age must be between 0 and 120")
        self._check_priority(priority)

        pid = self.next_id
        self.next_id += 1
        patient = {"id": pid, "name": name, "age": age,
                   "disease": disease, "priority": priority}
        self.records.insert(pid, patient)
        self._line(priority).enqueue(pid)
        self.undo_stack.push(("register", pid))
        self.save()
        return f"{name} registered successfully (ID {pid})"

    def revisit(self, pid, priority):
        """Add an existing patient to the queue again."""
        self._check_priority(priority)
        patient, _ = self.records.search(pid)
        if patient is None:
            raise ValueError("No patient found with this ID")
        if pid in self.emergency.to_list() or pid in self.normal.to_list():
            raise ValueError("This patient is already in the waiting queue")
        old = patient["priority"]
        patient["priority"] = priority
        self._line(priority).enqueue(pid)
        self.undo_stack.push(("revisit", pid, old))
        self.save()
        return f"{patient['name']} has been added to the queue"

    def call_next(self):
        line = self.emergency if self.emergency.size else self.normal
        pid = line.dequeue()
        if pid is None:
            raise ValueError("There are no patients in the waiting queue")
        self.treated.append(pid)
        kind = "emergency" if line is self.emergency else "normal"
        self.undo_stack.push(("call", pid, kind))
        self.save()
        patient, _ = self.records.search(pid)
        return f"Now seeing the doctor: {patient['name']} (ID {pid})"

    def undo(self):
        action = self.undo_stack.pop()
        if action is None:
            raise ValueError("There is no action to undo")
        kind, pid = action[0], action[1]
        patient, _ = self.records.search(pid)
        if kind == "register":
            self._line(patient["priority"]).remove(pid)
            self.records.delete(pid)
            self.next_id = pid
            message = "Registration has been undone"
        elif kind == "revisit":
            self._line(patient["priority"]).remove(pid)
            patient["priority"] = action[2]
            message = "Patient has been removed from the queue"
        else:  # call
            self.treated.pop()
            self._line(action[2]).add_front(pid)
            message = "Patient has been moved to the front of the queue"
        self.save()
        return message

    # ---------- searching & sorting ----------
    def search(self, mode, text):
        text = str(text).strip()
        if not text:
            raise ValueError("Please enter something to search")
        if mode == "id":
            if not text.isdecimal():
                raise ValueError("ID must be a number")
            patient, steps = self.records.search(int(text))
            found, method = ([patient] if patient else []), "AVL Tree Search"
        elif mode == "exact":
            ordered = merge_sort(self.records.inorder(), lambda p: p["name"].lower())
            found, steps = binary_search(ordered, text)
            method = "Binary Search"
        else:
            found, steps = linear_search(self.records.inorder(), text)
            method = "Linear Search"
        return {"results": found, "steps": steps, "method": method}

    def state(self, sort_by="id"):
        keys = {"id": lambda p: p["id"],
                "name": lambda p: p["name"].lower(),
                "age": lambda p: p["age"]}
        patients = merge_sort(self.records.inorder(), keys.get(sort_by, keys["id"]))
        return {"patients": patients,
                "emergency": self._details(self.emergency.to_list()),
                "normal": self._details(self.normal.to_list()),
                "treated": self._details(self.treated[::-1]),
                "tree": self.records.structure(),
                "undo_count": self.undo_stack.size}

    # ---------- helpers ----------
    def _check_priority(self, priority):
        if priority not in ("normal", "emergency"):
            raise ValueError("Priority must be Normal or Emergency")

    def _line(self, priority):
        return self.emergency if priority == "emergency" else self.normal

    def _details(self, ids):
        return [self.records.search(i)[0] for i in ids]

    def save(self):
        data = {"next_id": self.next_id,
                "patients": self.records.inorder(),
                "emergency": self.emergency.to_list(),
                "normal": self.normal.to_list(),
                "treated": self.treated}
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self):
        if not os.path.exists(self.data_file):
            return
        with open(self.data_file, encoding="utf-8") as f:
            data = json.load(f)
        self.next_id = data["next_id"]
        for patient in data["patients"]:
            self.records.insert(patient["id"], patient)
        for pid in data["emergency"]:
            self.emergency.enqueue(pid)
        for pid in data["normal"]:
            self.normal.enqueue(pid)
        self.treated = data["treated"]
