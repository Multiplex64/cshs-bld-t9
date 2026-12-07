from .filemanager import export_file, load_path
from .processor import process_frames_builtin

data = load_path("./tests/data/set1/")
newdata = process_frames_builtin(data)
export_file(newdata,"./tests/result.png")

"""
TODO: add functionality as a module, 
also add a way to make it run using the terminal like 
fgremover /path/to/images
"""