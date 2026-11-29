# TODOs for this project

## Right Now
- Make bugfixes and optimizations, clean up code
- Potentially switch fully from PIL/pillow to opencv-python for optimization

## Make a framework to power the system

- Create an engine with numpy and pillow that can be used to gather a series of frames and apply a function to each pixel
- This allows us to experiment with different functions, like mean amd median which can be used to combine the different images together

## Create working software

- Add the ability to process a large amount of frames and create the output image
- Test with various videos and image files
- Make sure it runs efficiently and doesn't crash with large sets of files
- Make it accept multiple file types

## Package the software

- Package the software into a python module that can operate effectively within projects
- Software can accept a folder path to a collection images or a video file perhaps, then output to a desired path
- Create a seperate UI frontend to make it accessible to users
