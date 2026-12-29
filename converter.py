"""PDF <-> EPUB conversion through the CloudConvert API."""
import os

import cloudconvert


def _task(job, name):
    return next(t for t in job["tasks"] if t["name"] == name)


def convert_file(input_path, output_format, output_dir):
    """Convert input_path to output_format and return the path of the new file."""
    cloudconvert.configure(api_key=os.environ["CLOUDCONVERT_API_KEY"])

    job = cloudconvert.Job.create(payload={
        "tasks": {
            "upload": {"operation": "import/upload"},
            "convert": {
                "operation": "convert",
                "input": "upload",
                "output_format": output_format,
            },
            "export": {"operation": "export/url", "input": "convert"},
        }
    })

    if not cloudconvert.Task.upload(file_name=input_path, task=_task(job, "upload")):
        raise RuntimeError("Upload to CloudConvert failed")

    export = _task(cloudconvert.Job.wait(id=job["id"]), "export")
    if export["status"] != "finished":
        raise RuntimeError("CloudConvert could not convert this file")

    result = export["result"]["files"][0]
    output_path = os.path.join(output_dir, f"output.{output_format}")
    cloudconvert.download(url=result["url"], filename=output_path)
    return output_path
