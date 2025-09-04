# OVERVIEW AND GITHUB REPO STRUCTURE

This project explores two shape detection approaches:  
- **Fast algorithm (OpenCV contouring + thresholding)** - efficient but less accurate
- **Slow algorithm (Lab colour comparison)** - highly accurate but slower

The `Fast` and `Slow` folders contain parts 1–4 for each method.  
Part 5 (ROS implementation) is provided in a separate folder and uses the Fast algorithm.  

# PART 1, 2 and 3

## FAST ALGORITHM

I came into this with limited OpenCV experience (my prior work in robotics relied on competition-specific libraries). To get started, I leaned on YouTube tutorials and GeeksforGeeks, and also used ChatGPT to supplement my research. The key to accurate shape detection is thresholding, which splits the foreground and background, making the foreground white and background black.

Key takeaways and iterations:  
- **Only binary thresholding**: failed because shapes varied in brightness (pentagon/rectangle too dark, circle too bright).  
- **Adaptive thresholding**: partially worked, but noisy backgrounds broke `findContours()`; so the image needed further processing to de-noise the background.  
- **Adaptive thresholding + block-by-block thresholding**: my attempt to “clean up” the background noise by making background colours homogenous; analysed the image in blocks of 10x10 pixels and based on the proportion that was white, made the entire block white or black; but shapes' edges were lost. 
- **Adaptive thresholding + GaussianBlur + binary thresholding**: GaussianBlur helped remove the variation in colour in the background, making everything greyer and then binary thresholding based on grey/white helped distinguish the shapes; very effective and efficient, so stuck with this

This algorithm ran efficienty and is extended to video in `part2.py`. It was partially usable for the background-agnostic task, but not as strong as I hoped — which pushed me to rethink the approach and build the Slow algorithm.  

Results in folder titled `assets`.

!(./assets/Fast-part1.png)


## SLOW ALGORITHM

After feedback from Ethan (at the PennAir info session and Office Hours), I rethought the problem from first principles, thinking about how I, as a human, am interpreting the shapes on the image. Humans detect shapes largely by colour differences. Colour remains homogenous within the shape, but varies in the background. 

Steps and insights:  
- Converted images to **Lab colour space** (closer to human perception than RGB).  
- Compared each pixel with its neighbours to the right and below
- Calculated the vector to represent the difference in colour between both pixels and then found the length of that difference vector
- By comparing this length to a threshold, that pixel was determined to be part of background or foreground
- This produced an almost perfect separation between background and foreground.  

Challenges:  
- The algorithm was slow since it looped over every pixel. Replacing for-loops with NumPy operations helped a bit but frame-to-frame video detection (`part2.py`) remained sluggish.  
- For part 3, the background was noisy even though shapes were detected perfectly. So, I combined this with GaussianBlur + binary thresholding from the Fast algorithm. This surprisingly improved both accuracy and speed (though I’m still unsure why it improved speed).  

PS: After going to office hours and speaking to Ethan again, I tried implementing a more efficient version of this algorithm by using pre-computed data from the previous frame, but selectively changing only a few pixels in a numpy array is extremely time consuming as opposed to assigning the entire array to a single variable. So, I was unable to make it more efficient. Yet this alternate version of part 2 is in a file called `alternate-testing.py` and is in the same folder.

Thus, if speed is important with acceptable accuracy, the fast algorithm works fine. But if accuracy is more important than speed the slow algorithm is better.

Results in folder titled `assets`.


# PART 4

3D coordinates of shape centers are derived using:  

\[
Z = f_x \cdot \frac{\text{circle\_real\_radius\_in}}{\text{circle\_computer\_radius\_px}}
\]
\[
X = x_2D \times \frac{Z}{f_x} 
\]
\[
Y = y_2D \times \frac{Z}{f_x} 
\]

Solving gives the 3D coordinates \((X, Y, Z)\).  

# PART 5

Reflections:  
- Couldn’t install ROS via standard instructions, so I used Anaconda.  
- With tutorials and trial/error, I managed to make it work.  
- I verified shape position and contour data in the output topic using `rqt`.  
- The number of contours identified gets printed in the command line window to verify that the algorithm is working properly.

# INSTRUCTIONS TO RUN CODE

Code for parts 1 to 4 can be run in Python after installing the necessary libraries. Code for part 5 can be run using the ros2-kilted version in the command line.

