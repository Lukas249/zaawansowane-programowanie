from pathlib import Path


def find_result_by_id(task_id, folder="./analyzed_images"):
    matches = list(Path(folder).glob(f"{task_id}-*"))

    if not matches:
        return None, None

    file_path = matches[0]

    people_count = int(file_path.stem.rsplit("-", 1)[-1])

    return people_count
