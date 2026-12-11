from database import get_task


def get_number_of_people(task_id):
    task = get_task(task_id)
    if task is None:
        return None
    return task["number_of_people"]


def get_task_status(task_id):
    task = get_task(task_id)
    return task["status"] if task else "not_found"
