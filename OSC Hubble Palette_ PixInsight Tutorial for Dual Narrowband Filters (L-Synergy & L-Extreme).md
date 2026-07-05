---
title: "OSC Hubble Palette: PixInsight Tutorial for Dual Narrowband Filters (L-Synergy & L-Extreme)"
source: "https://www.youtube.com/watch?v=t_hU3cHkKHI&list=WL&index=1&t=164s"
author:
  - "[[The Space Koala]]"
published: 2025-09-19
created: 2026-07-05
description: "Step by step process of creating a true Hubble Palette (SHO) image using a one-shot color camera together with the Optolong L-Extreme and the new Optolong L-Synergy filters.!!UPDATE - The L-Synergy"
tags:
  - "news/clippings"
media:
---
![](https://www.youtube.com/watch?v=t_hU3cHkKHI)

Step by step process of creating a true Hubble Palette (SHO) image using a one-shot color camera together with the Optolong L-Extreme and the new Optolong L-Synergy filters.  
  
!!UPDATE - The L-Synergy filter is now available  
Europe: 289 EUR https://bit.ly/lsynergy  
US: 279 USD https://bit.ly/46CqdvX  
  
I’ll show how to:  
• Organize and calibrate the data in PixInsight using WBPP  
• Extract and combine the channels (Sulfur, Hydrogen, Oxygen)  
• Integrate the oxygen signal for the best signal-to-noise ratio  
• Build the SHO image with ChannelCombination  
• Balance the colors with background neutralization and color calibration  
• Stretch the data and refine contrast with Curves  
• Process the stars separately and add them back into the image  
• Make final adjustments for a clean, balanced result  
  
If you’re interested in going beyond “faux Hubble palette” tricks and actually building a real SHO image from OSC narrowband data, this tutorial will guide you through the complete workflow.  
  
Let me know in the comments which version you prefer — the greener, more classic Hubble palette or the golden-blue look that came out in this session.  
  
#HubblePalette #Astrophotography #PixInsight #Optolong #SHO #TheSpaceKoala

## Transcript

**0:00** · A few weeks ago, I posted a review on the new Optalong Lyn Synergy filter, which is Optalong's new dual narrow band filter aimed at capturing sulfur and oxygen. It's designed to be used together with the already very popular L Extreme filter, which collects hydrogen and oxygen. As part of the review, I tested the filters together as recommended, and then I showed you and not just the individual results, but also explained the highle process. as I went through to combine them.

**0:29** · Finally, I showed the true Hubble palette image I was able to create with these two filters. I received quite a few requests to explain in more detail how I put those filter images together, and that's exactly what we're going to do today. Of course, you can also follow this tutorial if you're working with dual pan images from any other brand. Let's get right into it. My name is Luta and you're watching the Space Koala.

**0:59** · So, why are we even trying to do all of this? The reason is simple. We want to create proper Hubble pallet images. As explained in the L Synergy review, the Hubble palette maps sulfur to red, hydrogen to green, and oxygen to blue.

**1:15** · It's not just an aesthetic choice. It actually highlights the chemical composition and structure of a nebula.

**1:22** · The challenge is that with a oneshot color camera, hydrogen and sulfur both fall into the red channel, which makes them impossible to separate. That is exactly why the Lyn Synergy filter is so valuable. It isolates sulfur, and when you combine it with the L Extreme, which captures hydrogen and oxygen, you can finally have three distinct channels for a true Hubble palette. This is far superior to using a faux hubble palette where you just reassign colors in software without really having the data.

**1:54** · Basically face value processing that doesn't give you the real thing. As we are working with two filters, one of them collects sulfur and oxygen and the other one collects hydrogen and oxygen.

**2:04** · It's clear that we have to find a way to combine all of their respective channels in order to end up with three new channels, sulfur, hydrogen, and oxygen.

**2:14** · The way we do this is fairly straightforward. From the L extreme, we extract the red channel, which gives us hydrogen. From the Lynnergy, we extract the red channel, which gives us sulfur.

**2:25** · And then for oxygen, we take all of the remaining data, meaning the green and the blue channels from both the L synergy and the L extreme, and combine those together to form our oxygen channel. At the end of this process, we have three separate images, sulfur, hydrogen, and oxygen. We then assign them back into a color image with sulfur going into the red channel, hydrogen going into the green channel, and oxygen going into the blue channel. When we combine these, we end up with a beautiful and wellbalanced Hubble palette image.

**2:55** · So now let's see how we can actually do all of this in Pix Insight. We start out by having all of our images already. In my case, I organized them into folders. I have one folder for the L Sergy and then one folder for the L Extreme. Of course, each of them has their respective flat frames. This is very important. You're always going to need separate flat frames for each filter. For the processing, we're just going to use WBPP in pix inside. So, we add all of our light frames and our flat frames.

**3:25** · We also need to make sure that we have some sort of calibration frames included. In my case, I'm just using biases uh with this camera. I don't tend to use darks a lot. In the lights tab, we make sure that image registration is turned on.

**3:42** · Image integration is of course turned on as well. I also like to have autocrop on. You don't have to do that, but it's just my preference. Everything else in this tab, you can leave according to your own workflow or preferences. In the calibration tab, you can see that there are some issues right now. In this case, I'm going to turn off cosmetic correction because I'm not using any darks and without darks, I can't do cosmetic correction. Everything else I just leave as default. So in total across both filters, we have 11 hours and 40 minutes of integration time.

**4:15** · At this point, I just select our target directory and run the process. Once the process has finished running, we end up with a number of master frames. I'm going to open the two autocropped versions of both master frames that we got with the two filters.

**4:36** · So once we have our master frames open, the one with the L synergy and the one with the L extreme, we can have a look at them. As we already discussed last time, they look vastly different. The L extreme is much more on the red side, whereas the L Sergy is looking much more green from the oxygen. I will rename them HO for the L extreme and S O for the L Sergy filter. This is just to remind me of which channels I want to use from each of the images.

**5:05** · The only thing you're going to do on these images at this stage if you want to is the convolution. That is something that should correspond entirely to the whole optical system you had. In my case, I used two separate telescopes for the two images. So, of course, I cannot process them at the same time for deconvolution.

**5:28** · I'm going to open up Blur Exterminator and I will just use this on this small section right here and see if I can do any sharpening. Obviously, it works, but it is very strong and unnatural for my liking. So, I'll turn it down a notch and a little bit more. Now, it looks a bit more um natural. So, I'm going to use this setting and blur exterminator on this image.

**5:56** · And then I will also I've also decided to use the same thing on the other image as well. Of course, the PSFs will be automatically calculated for the other image. After we're done with the deconvolution, we're basically finished with these images. From here on, we're not going to be working on them as complete pictures. We're just going to examine the stars for a second.

**6:19** · I remember last time I processed this, I decided not to use the stars from the overall combination and instead I kept only the ones that came from the HO image. But essentially this is the point where you would make that decision. So what I'll do is simply duplicate this image. I'll rename it H O for stars so I remember why I have uh this picture there. And then I'll just set it aside for now. It's time to get our channels in order. I'm going to use the channel extraction process in Pix Insight.

**6:50** · I'll leave everything on default and simply execute it on the L extreme image which will give me three separate images for the three channels. And then I'll do the same on the L synergy image which will also give me three channels from that picture. Remember HO so the L extreme has hydrogen in the red channel. So, what we have in the red channel there is our hydrogen signal. At this point, I'll just rename it H.

**7:21** · And we're done with the hydrogen. Next, the same thing. We remember that the L synergy has sulfur in the red channel. So, we'll do the exact same thing. Take the red channel of the L synergy, rename it S for sulfur, and set it aside. What we're left with are the two green and two blue channels from the two filters. And all of these actually contain only the oxygen signal.

**7:50** · So in order to get the best possible signal to noise ratio, I'm going to be saving all of these separately. I'll create a new folder called integrated. And I'll simply save these four images there. You can just click save as or you can press commandshifts on the Mac. I don't know what it is on Windows. I suppose it would be control shift S. But in any case, you just save the four images separately.

**8:19** · Once we're done with that, I'm going to open up the process image integration. I'll load the four images that we just saved in the new folder separately. All of them together. Now, in terms of the parameters, you can do what you want, but I usually leave most things at their default settings. Um, I will set a rejection algorithm, though.

**8:46** · Since we only have four images, we cannot use anything nice like linear fit cliin. So, I'm going to have to use winds sigma clipping. Everything else here just stays on default. And then I'll click on execute global which will generate the integrated image for me. So this is our integration. It contains all of the oxygen signal. So I will just rename it O.

**9:11** · And at this point we have our three separate channels that we're going to use to set up our Hubble pallet or SHO image. We can actually already do that right now. I'm going to be using the channel combination tool. We'll fill in the three slots with the names of our pictures. So, S, H, and O.

**9:34** · And also, you can just open up the little images and drag and drop their labels into the slots. And then we just click the circle to execute globally.

**9:43** · And right away, we have our SHO image.

**9:46** · What we see is that I'll just rename it right away. If I auto stretch this, what we see is the whole thing is green. If I turn off the linking and the screen transfer function, that should give us a better idea of what the picture really looks like at this stage.

**10:05** · At this point, you can see that the stars are really, really not nice. So, we can go ahead and get rid of them right away. I'm going to do that immediately with Star Exterminator. We knew ahead of time they wouldn't be super nice. That's always the case with the narrow band images.

**10:21** · Once the stars are gone, we're left with a pure SHO image. Now, while the colors look quite nice, remember if you link them together, they don't actually look like this. The whole thing is still green. So, what we'll try to do now is rebalance the channel so the final image looks more balanced overall. This is where color calibration comes in. What this step really does is fix the white balance of the image.

**10:50** · Making sure that the areas that should be neutral like the background actually appear neutral and what that the relative strengths of the colors are properly balanced.

**11:02** · Without this step, the SHO image would stay overwhelmingly green, which is normal because 90x% of the signal out there is hydrogen. So to do this, we're going to run a color calibration process. First, I'll open up background neutralization. Then, I'll define a small preview in a relatively dark area of the image. This will be our background reference. This is because we are super zoomed in into this nebula here and we do not have any actual background.

**11:32** · And I'll set that small dark preview as my reference and execute the process. So, this is what we look like right now. Next, we're going to open up color calibration. For the white reference, I'll define a nice bright part, essentially most of the nebula.

**11:49** · And for the background reference, I'll use the same dark preview we defined earlier. It is also important here to turn off structure detection in the white balance area. After this step, we end up with a very balanced hub pallet image that already looks much closer to what we want. So, let's take a look at the unstretched image.

**12:11** · While we're still technically in the linear stage, since we changed the histogram so much by applying the color calibration, the image now looks almost nonlinear. We'll just keep that in mind and move ahead with a general stretch.

**12:31** · I'm going to be using a generalized hyperbolic stretch for this. I will place my symmetry point at the left um wall of that little mountain of signal and then start adjusting the stretch factor and the local intensity until I reach a point where the image looks nice. There really isn't a strict rule for this. You just have to watch the screen and go by what you like. At this stage, the image looks pretty good.

**13:00** · From here, we can start shaping the image to our liking. At this point, I'm mostly going to be using the curves transformation tool. I always check the live preview and start applying curves carefully.

**13:17** · I make sure not to lose detail in the dark nebula region between the North America and the Pelican Nebulas because that area is super dusty and really dark, but it still has important detail that we we want to preserve. So, what I'm going to do is compress the image a little bit on the luminance curve. I'll bring down the white point slightly.

**13:46** · This darkens the whole image, especially the brighter parts, but it compresses um the dynamic range in a way that allows me to apply a stronger curve later and achieve more contrast without losing faint detail in the background. At this stage, you can also experiment with the white balance if you like. The blue curve in particular changes the overall mood of the image dramatically. If you push it up, you get into that golden blue by color look.

**14:19** · And if you pull it down a little bit, you'll see the image shift into a much more greenish tone. For now, I'll just leave that at zero. But it's good to know that you can control the whole vibe of the image quite a lot here by adjusting the color curves. I will however increase the saturation a little bit after tweaking it. I'm happy with these settings for a first round of curves. I'll apply them. And I think this gives us a very nice looking image to continue with.

**14:50** · So the only thing missing from here is our actual stars. Let's add them back. Remember we have our separate star image called HO for stars. Now let's see how we can turn that into a semidecent starfield image.

**15:08** · We'll start by opening it up. And the first step is to plate solve the image.

**15:13** · Since it already has all the coordinates, this should go fairly easily. Once the plate solution is done, we can open up spectr photoometric color calibration and pixs inside and switch to the narrow band filters mode. Then I'll modify the default filter widths from 3 nanometers to 7 nanometers which is correct for the L extreme filter. And of course we need to make sure we optimize for stars. This step will make the star colors as realistic as possible.

**15:44** · I mean they'll never be truly realistic with narrowband filters, but this way they'll look better than they would otherwise. And in just a few seconds, we have our star optimized image. These are the stars that we're going to use in the final picture. What we do next is stretch them. I'll remove the SDF and once again open up the generalized hyperbolic stretch tool.

**16:10** · This time I'll stretch all the way from the left without moving the symmetry point. And I'll slowly stir stretch in until I'm happy with how the stars look.

**16:23** · I'll zoom into a small area to check.

**16:26** · What I want is for the smaller stars to start showing up clearly while the larger stars don't get blown out. The way to achieve this is by adjusting the local intensity so that the curve is flatter which prevents the cores of the brighter stars from saturating. Once I'm satisfied with the stretch, remember this image is only for the stars. We don't really care about what the nebula looks like. With that done, I'll open up star exterminator again.

**16:58** · This time I'll use a large overlap setting and let it generate our starfield. So, we have our starfield and now we have to put it back onto the image. I'll copy the name of the starfield and see what happens if you add it back using pixel math. So yeah, I'm using pixel math to add back the stars with the combination operation uh set to screen.

**17:26** · This is generally the right way to add stars back instead of just straight mathematical addition.

**17:36** · After adding the stars, I recommend doing your final curves adjustment uh with the stars already in place and that way they integrate better into the image. Now I just remembered the previous image that I posted um and showed in the original video and it looked quite different. So I opened it up and indeed they are vastly different.

**18:02** · Last time the balance was much more green whereas this time I ended up with a golden blue palette. This wasn't intentional. I was I also wasn't trying to recreate the image from last time.

**18:15** · That's just how the color calibration worked out with different parameters and I guess I was in a different mood. I wouldn't say that one is better than the other this time. I probably paid more attention to the dynamic range in the dark nebula regions, which I think looks better, but I also like some of the green tones that came out last time and didn't appear here. So really, they're just two different takes.

**18:42** · If you've made it this far in the video, let me know in the comments which one you prefer, the green or more classic Hubble palette or the golden blue version that we got this time. So, this image now is 99% done.

**18:59** · Realistically, I would take it into another piece of software for final touch-ups, cropping out any weird edges, or making any less small adjustments. At this stage, it's really up to your taste. The image as a Hubble palette photo is ready and from now on you can push it in any direction you like. I hope you guys found this helpful and I hope that it lived up to your expectations in terms of tutorial for this type of processing.

**19:27** · It's been a long time since I posted a processing video. So let me know if you want to see more of this or if there is something specific you'd like me to cover. I'll try. Although of course it depends on what kind of raw data I have available.

**19:45** · Thank you very much for watching. If you enjoyed the video and haven't yet subscribe to the channel, please do so.

**19:49** · It really helps me out and gives me feedback on the type of content people are enjoying. This weekend is the new moon. I'm expecting clear skies and there's also a star party. So, I'm really looking forward to that. And I also have some more interesting content coming soon. So, thank you very much and until next time, I wish you clear skies.