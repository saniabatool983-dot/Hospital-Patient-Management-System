"""All data structures and algorithms (implemented from scratch)."""


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class Queue:
    """FIFO queue (linked list). First in, first out."""

    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, value):            # add at rear: O(1)
        node = Node(value)
        if self.rear is None:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def dequeue(self):                   # remove from front: O(1)
        if self.front is None:
            return None
        node = self.front
        self.front = node.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return node.value

    def add_front(self, value):          # only for undo: O(1)
        node = Node(value)
        node.next = self.front
        self.front = node
        if self.rear is None:
            self.rear = node
        self.size += 1

    def remove(self, value):             # Remove an item from the middle: O(n)
        prev, cur = None, self.front
        while cur:
            if cur.value == value:
                if prev:
                    prev.next = cur.next
                else:
                    self.front = cur.next
                if cur is self.rear:
                    self.rear = prev
                self.size -= 1
                return True
            prev, cur = cur, cur.next
        return False

    def to_list(self):
        items, cur = [], self.front
        while cur:
            items.append(cur.value)
            cur = cur.next
        return items


class Stack:
    """LIFO stack. Last in, first out (Undo)."""

    def __init__(self):
        self.top = None
        self.size = 0

    def push(self, value):               # O(1)
        node = Node(value)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self):                       # O(1)
        if self.top is None:
            return None
        node = self.top
        self.top = node.next
        self.size -= 1
        return node.value


class TreeNode:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.height = 1


class AVLTree:
    """Self-balancing Binary Search Tree. Key = patient ID."""

    def __init__(self):
        self.root = None

    def _height(self, node):
        return node.height if node else 0

    def _update(self, node):
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _rotate_right(self, y):
        x = y.left
        y.left = x.right
        x.right = y
        self._update(y)
        self._update(x)
        return x

    def _rotate_left(self, x):
        y = x.right
        x.right = y.left
        y.left = x
        self._update(x)
        self._update(y)
        return y

    def _balance(self, node):
        self._update(node)
        diff = self._height(node.left) - self._height(node.right)
        if diff > 1:        # left side is heavier
            if self._height(node.left.left) < self._height(node.left.right):
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        if diff < -1:       # right side is heavier
            if self._height(node.right.right) < self._height(node.right.left):
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        return node

    def insert(self, key, value):        # O(log n)
        self.root = self._insert(self.root, key, value)

    def _insert(self, node, key, value):
        if node is None:
            return TreeNode(key, value)
        if key < node.key:
            node.left = self._insert(node.left, key, value)
        elif key > node.key:
            node.right = self._insert(node.right, key, value)
        else:
            node.value = value
        return self._balance(node)

    def search(self, key):               # O(log n); returns (value, steps)
        node, steps = self.root, 0
        while node:
            steps += 1
            if key == node.key:
                return node.value, steps
            node = node.left if key < node.key else node.right
        return None, steps

    def delete(self, key):               # O(log n)
        self.root = self._delete(self.root, key)

    def _delete(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            successor = node.right
            while successor.left:
                successor = successor.left
            node.key, node.value = successor.key, successor.value
            node.right = self._delete(node.right, successor.key)
        return self._balance(node)

    def inorder(self):                   # all records in ID order: O(n)
        result = []

        def walk(node):
            if node:
                walk(node.left)
                result.append(node.value)
                walk(node.right)

        walk(self.root)
        return result

    def structure(self, node="root"):    # Return the tree structure for the frontend
        if node == "root":
            node = self.root
        if node is None:
            return None
        return {"id": node.key, "name": node.value["name"],
                "left": self.structure(node.left),
                "right": self.structure(node.right)}


def merge_sort(items, key):
    """Stable sorting, hamesha O(n log n)."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged + left[i:] + right[j:]


def linear_search(items, text):
    """Find any part of a name. O(n)."""
    text = text.lower()
    found, steps = [], 0
    for item in items:
        steps += 1
        if text in item["name"].lower():
            found.append(item)
    return found, steps


def binary_search(sorted_items, name):
    """Find the full name (the list must be sorted by name). O(log n + k)."""
    name = name.lower()
    low, high, steps = 0, len(sorted_items), 0
    while low < high:                    # pehli matching position dhoondo
        steps += 1
        mid = (low + high) // 2
        if sorted_items[mid]["name"].lower() < name:
            low = mid + 1
        else:
            high = mid
    found = []
    while low < len(sorted_items) and sorted_items[low]["name"].lower() == name:
        found.append(sorted_items[low])  # Include all patients with the same name
        low += 1
    return found, steps
