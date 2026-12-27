# MediQueue - Hospital Patient Management System

**Name:** Sania Batool  
**Department:** BS AI

## How to Run
1. Install Python 3.8+ from python.org. On Windows, select "Add Python to PATH".
2. Extract the ZIP file.
3. Open a terminal/Command Prompt in the `hospital_dsa` folder.
4. Run: `python app.py` (Mac: `python3 app.py`)
5. Open http://127.0.0.1:8000 in your browser.

No libraries need to be installed. Press Ctrl+C to stop the server.

## Real-World Problem
Hospitals can have long waiting lines. Emergency patients need to be seen first, and finding old patient records quickly can be difficult.

## Where DSA Is Used
| Topic | Where It Is Used | Time Complexity |
|---|---|---|
| Queue | Emergency and Normal waiting lines | enqueue/dequeue O(1) |
| Stack | Undo button | push/pop O(1) |
| AVL Tree | Patient records (by ID) | insert/search/delete O(log n) |
| Merge Sort | Sorting by ID, Name, and Age | O(n log n) |
| Linear Search | Searching by part of a name | O(n) |
| Binary Search | Searching by full name | O(log n) search, but sorting first takes O(n log n) |

## Files
- `dsa.py`: Data structures and algorithms (the most important file)
- `hospital.py`: Hospital logic
- `app.py`: Backend server
- `static/`: Frontend (HTML, CSS, JavaScript)
- `data.json`: Stores data (created automatically)

## Demo (Presentation)
1. Register two Normal patients and one Emergency patient.
2. Click **Call Next Patient**: the Emergency patient will be called first.
3. Click **Undo**: that patient will return to the front of the queue.
4. Search by ID and view the number of steps.
5. Add seven patients and view the tree: the AVL tree balances itself automatically.

## Viva Questions
- **Why use a Queue?** Patients are served in the order they arrive (FIFO).
- **Why use a Stack?** The most recent action is undone first (LIFO).
- **Why use an AVL Tree instead of a simple BST?** IDs keep increasing. A simple BST could become a straight line, making search O(n). AVL rotations keep the height O(log n).
- **Why use Merge Sort?** Its worst-case time complexity is O(n log n), and it is stable.
- **What is required for Binary Search?** The list must be sorted.
- **Why use two queues instead of a priority queue?** There are only two priorities, so two queues are simple and provide O(1) operations.

## Limitations
- Undo history is cleared when the application restarts.
- This small project uses a JSON file; a larger system would typically use a database.
