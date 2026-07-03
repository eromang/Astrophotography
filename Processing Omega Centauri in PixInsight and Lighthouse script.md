---
title: "Processing Omega Centauri in PixInsight and Lighthouse script"
source: "https://www.youtube.com/watch?v=IFv8lWioMVE&t=419s"
author:
  - "[[Neven Krčmarek]]"
published: 2026-07-01
created: 2026-07-03
description: "In this video I'm processing a globular cluster Omega Centauri taken by my friend Stjepan Prugovečki. The process is from a linear stage up to the final edit..."
tags:
  - "news/clippings"
media:
---
![](https://www.youtube.com/watch?v=IFv8lWioMVE)

## Transcript

### Intro

**0:00** · Hello my fellow astronomers and welcome to my channel. On today's agenda, I will process this amazing image of Omega Centuri.

**0:13** · \[music\] This image was photographed by my dear friend Stean Pugovichki in Namibia. You can check his gallery on Astrobin. He already has three images from Namibia. They look fantastic. And also, you have a gallery full of exotic nebulas, galaxies, clusters, and even comets. So, be sure to check that out.

**0:43** · Thank you, Stefk. So, let's have some fun. First of all, you will see this green line. That means that the image is what?

### STF

**0:54** · in linear stage. It is in linear stretch, not stretched. Let me pull out the SDF function. And this is the correct image now in linear stage.

**1:13** · So, let me stretch it.

**1:16** · If I link the channels, it will be a bit green. So, that's okay.

### Dynamic Crop

**1:22** · First tool I'm going to use is a crop tool or dynamic crop tool. Let me zoom in and let me see those edges. As you can already see, we have some blurred stars on the right side. Let me check the other side. The other side is great.

**1:45** · Down is great. Okay, we have some tilt going on here.

**1:52** · Okay, let me zoom out and I can press control and move so we have the aspect ratio locked in.

**2:05** · Let me crop this. I will put it in the center. I want to avoid this star because it's on the edge.

**2:14** · And I want to avoid the edges of the image because we have some residual from the stacking. You can see this.

**2:29** · It's also visible here. You always want to crop that.

**2:37** · And we'll crop some blurred stars.

**2:43** · Okay, I think this is looking nice.

**2:48** · Okay, let's execute it. Bam.

**2:54** · Beautiful.

### Plate Solve

**2:57** · Now we can image solve.

**3:01** · We don't need to do that, but let me show you how. I already have the icon here.

**3:09** · Let's go to right click on the mouse.

**3:12** · Execute in a global context.

**3:15** · I already input the right coordinates.

**3:19** · Only the date is not 2000. It's 266 15 22.

**3:29** · Focal ratio. I did prepare the online star catalog and just click okay. Now we have a plate solved image and we can continue on. As this was shot from Namibia, the gradient is almost invisible. But we will go through gradient correction.

### Gradient Correction

**3:50** · Just the standard default settings without structure protection, no convergence. And let's see the gradient model.

**4:01** · Just drag this onto the image and let's see what it does.

**4:10** · Okay, let me just stretch the gradient with STF.

**4:16** · Okay, this is a gradient. It's almost nothing.

**4:22** · Okay, let's close that. Let's close this. And also this. We can see maybe before after.

**4:30** · Wow, there is no gradient. We should all move to Namibia and photograph the space. Okay, let's move on.

### BlurXterminator

**4:46** · So, because we have a problem with the tilt on the right side of the image, you see almost all of the stars from the center to the right are a bit blurry.

**4:59** · And we have a double defraction spikes on the bigger stars on the left side. Is everything quite okay? So in this instance I must use blur exterminator.

**5:17** · I will just set it on the correct only and apply it to the image.

**5:27** · Okay, it's done. Let me see the result.

**5:31** · I already see it's perfect.

**5:38** · It also fixed the double defraction spikes.

**5:42** · Amazing tool. What can I say? But if you already have it, you know it.

**5:49** · \[music\] Let me see the before after. Okay, the stars on the left are actually a little bit blurry, but they are just fine if you ask me. It's a little bit of correction, not that much. And on the right side, we have some pretty big correction.

**6:22** · Amazing tool. What can I say?

**6:26** · Let me see the lower part.

**6:31** · Look at this.

**6:34** · Amazing.

**6:40** · Before, after. Before, after. Of course, this tool is $100, so it's it is expensive.

**6:57** · Let's move on.

### Old School Color Correction

**7:00** · Now, I will do an old school color correction. I will not use any exotic tools. I will just use background neutralization and color correction.

**7:13** · First of all, I will make some previews.

**7:18** · I need a background.

**7:25** · I will choose this. And I will mark the whole cluster.

**7:35** · And this is a setup for this two tools.

**7:40** · First preview. I will drag the preview onto the region of interest and apply the tool on the image. Just drag the new instance here or you can press this square button.

**7:57** · Okay, let me again I will link the channels now.

**8:05** · Okay, we neutralized the background. And now let's color correct this image. Also go to the preview. Drag it here onto the background reference and drag this part onto the reference image.

**8:25** · Click on the main image. And let me push square or F5.

**8:34** · And it's color corrected now. Let me stretch it again. Okay, perfect. We can now close the close the previews. Okay, just one preview. I will close this preview. I don't need that. I will need this preview for stretching.

**8:51** · Let me close this. And it's already looking great if you ask me.

**8:57** · You can see now when you took an image from a good sky, you don't have to use so many tools to correct. Uh if this image was not tilted, uh I didn't have to use blur exterminator because it was already great on the left side.

**9:20** · So gradient correction also I barely touch the gradient because there is no existing gradient on the image just a little bit of something.

**9:34** · So these tools are almost not needed.

**9:39** · So, we left off with the SDF crop image solve also doesn't have to be applied.

**9:48** · Just background naturalization, color calibration, and stretching.

**9:53** · Isn't that wonderful?

**9:56** · The better the sky, the less tools you need to edit an astro image.

**10:05** · at least this regular OSC RGB data without any H alpha and oxygen. Let's move to the stretching part. I will use this tool multiscale adaptive stretch.

### Multiscale Adaptive Stretch

**10:24** · It is a new tool in Pixite fairly new and I really like it. First of all, we have to remove this virtual stretch with STF and we can go to the preview.

**10:44** · Before the preview, I will drag this background to the preview because \[music\] this tool has the background reference.

**10:56** · So, I will use that. I will open the preview and you already see the effect of the default stretched image and it it's looking great. I don't have to touch anything. This is amazing.

**11:16** · Look at this.

**11:18** · I really don't have to touch anything. I really like this.

**11:23** · But let me move some sliders and see the effects.

**11:31** · Okay.

**11:33** · A little bit.

**11:36** · Refresh this.

**11:40** · Okay.

**11:47** · We can remove the glow from the cluster by intensity in the contrast recovery because maybe this is too shiny and it is a shiny core. What can I say?

**12:06** · But we don't see the stars and I want to see the stars. So, we can lower it down a bit. Let's say on the half we can see it now.

**12:18** · I don't know what to say. This is good.

**12:22** · The color saturation it also looks very promising.

**12:29** · And I will just apply this and move on.

**12:41** · Now close the preview.

**12:44** · Close the tool.

**12:47** · Remove the preview. \[music\] And we are now having a stretched image. And we also having a lighthouse party.

### Lighthouse Party!!

**12:58** · Finally, here we are in the lighthouse version, 121.

**13:05** · Okay, let's start with the editing.

**13:09** · This is already looking very good. So the the light lighthouse part will be just a fine tuning of this already beautiful image.

**13:21** · So I will will begin with the highlight slider. We can see in the histogram we do have some clipping here in the logarithmic is better shown but okay let's do some

**13:40** · highlights must my best tool for the job and let's lower the highlights I want to lower it even more to see this these stars okay now We did remove the glow. I don't want to remove the glow.

**14:03** · Let's say we want to recover some of the glow. It's not looking good. This is for protection. Star core protection. And the glow is very bright. So he thinks it's part of the star. So we have to be careful with this. I will not use this slider at all for this stretch.

**14:28** · I will just make it more to bring back the glow but to also see the stars.

**14:38** · And this is more like it. Let me show you the before after. It's maybe even let me lower the highlight recovery.

**14:56** · Okay, it's looking better if you ask me.

**15:08** · Beautiful.

**15:10** · You can also see now the histogram.

**15:13** · So that the the stars that that were clipped are now moved to the left and the histogram looks much better now. This is done only with the highlights.

**15:28** · So now let's move on to the background.

**15:31** · Now we can see let me show you. We'll go here and click control to see the value of this pixels is46.15.

**15:45** · Let's say it's a bit bright. So we will lower down the blacks.

**15:57** · Okay, we can do that better.

**16:04** · Okay, now it's really contrasty.

**16:08** · I will move it. Okay, first of all, let's see the values here.

**16:15** · 09.10.

**16:17** · Okay, maybe this is a bit too much. So, let's move to the point minus4 in the blacks.

**16:29** · Everything above 10 is great for me or everything between \[music\] 10 and5 is a good background for any space image.

**16:44** · Already looking great.

**16:47** · So this is a fine tune. You can see we lower \[clears throat\] down background, we lower down the highlights, and we did a little bit of tweaking \[music\] that makes this image even a bit a tiny bit better. Now I want to do some clarity. I will try some clarity.

**17:08** · Let me lower down the clarity radius.

**17:11** · And we have only stars. So I will lower down. We don't have any large scale textures. \[music\] I will lower down to two and I will make some clarity. You can see it already. I don't know you can see it on your screen, but it sharpened the stars a bit. As I said, this is for a fine tuning.

**17:38** · That's the last step of the image processing and it can make a big difference. Let me go overboard.

**17:52** · Now you can see it. Okay, it's oversharpened, but you can see the effect that does the clarity.

**18:02** · It really destroyed our image now. So, I'll lower it down, make it to two pixels, and \[music\] see what do I like here.

**18:16** · the clarity effect effect also has on the background.

**18:21** · It's the nature of that effect. So I'll must I'll must be careful with it until we'll have some sharpening tools in this script. It's on the list.

**18:37** · So don't worry. This is amazing. Look at this galaxy.

**18:43** · We can pixel pip this image and find galaxies across.

**18:51** · I think it's somewhere. Okay, here it is. Here's one more galaxy. Amazing.

**19:03** · Okay, let's see the before after looking nice.

**19:31** · I'll just play with the clarity slider.

**19:33** · Now, it's all about casual refinement.

**19:44** · Do not get oversharpen.

**19:48** · Let's say I like this.

**19:52** · Well, we don't have to say it. I do like this.

**19:56** · And I can also do some noise reduction, but we don't have any noise. But let me just move it a little bit.

**20:14** · Let's say 16.

**20:18** · Before. After.

**20:24** · Move it to 32.

**20:28** · Now I can see it now. It's a little bit softer, but it looks nice.

**20:42** · Okay, I will leave it at 25 for now because I don't have to use the noise reduction because there is no noise here.

**20:54** · And now I will click on the create new image and apply and continue.

**21:04** · So, I'm now done with these tools, but I'm not done with the image.

**21:14** · That's why the apply and continue exist because you can do your stuff with the sliders, but you also want to do some other stuff with luminosity masks or some other fine adjustments after after this because I do like this and then I don't want to uh now do some other tweaks because I could make it worse.

**21:44** · So the part of the apply continue will give us some kind of the saved image.

**21:54** · Let's click it.

**22:03** · Oh my god, it's still hot here in Croatia and I might must drink a lot of water.

**22:13** · Okay, it's done. It's a big It's a bit big image. So that's why he's going a little bit longer.

**22:24** · Okay, now I want to have some more saturation in the \[music\] stars. And now I will use some luminosity masks.

**22:36** · Let me enable lights one. I want to target.

**22:41** · Let me see now the mask. Just the mask.

**22:46** · Okay, let me see the second.

**22:52** · Okay, I like this or this.

**22:57** · I will make the depth one.

**23:01** · removed show mask and let me crank up the vibrance.

**23:10** · What are we doing now? The masks, the luminosity mask targets only the stars.

**23:16** · You can see it here. So everything white is a target and when I apply vi vibrance, it targets only the white part of the stars. Anything black or \[music\] dark is affected much less or none.

**23:35** · So the background is not affected with this slider. And that's what we want here. We want to affect only the stars because the colors \[music\] are maybe not that good. \[clears throat\] They're a bit washed out. So we want to target just the stars here. And I already do like the \[music\] effect.

**23:57** · Great. It's amazing. Look at this. Look at this stars.

**24:05** · Amazing.

**24:10** · Now I will also apply and continue.

**24:16** · Okay, it's done. Everything is reset now. \[music\] The image looks amazing. Have you noticed that there is no green here?

**24:32** · So strange, right?

**24:35** · But I did noticed that there was some magentas.

**24:41** · You can see it here and here. And I don't like magentas on my stars. So I will try and remove that. And the tool for that is in the additional tools.

**24:55** · It's called inverse magenta removal. So we must click this button.

**25:02** · And now with the sliders we are removing the green from the inversed image because the on the inversed part the the magentas turn to green. And you can already see the effect. It will only target the magentas in the image. Let me show you. Okay, now you see it.

**25:27** · Of course, I overdone it. It's not that hard because now we are introducing greens in the image and I already see the greens here on the part \[music\] of the stars. So let's move it to let's say 30 maybe 45.

**25:49** · Okay 45 looks great. Let me see the whole image.

**25:57** · We didn't affect anything else.

**26:02** · You can see on this star some residual \[music\] magentas, maybe a bit of reds and the star turns a bit yellowish now without those magentas part.

**26:20** · So looking great. Let me now apply. It's a small it is a small change. So I I will apply it on the existing image. I will not create a new image \[music\] this time. So apply it and continue.

**26:36** · So it will apply it on this image and continue with this image. The image name is Omega Centauri Lighthouse Lighthouse.

**26:43** · I will work on this naming. Uh so I forgot to fix that.

**26:52** · But it's okay.

**26:55** · Everything else works fine.

**26:58** · Apply and continue.

**27:01** · Okay.

**27:02** · And now as we lower down the magentas, I will use some removal of the greens.

**27:14** · Just a tiny bit.

**27:16** · Let me say also 30 to see the effect.

**27:23** · It can be seen here on these edges of the blue stars.

**27:32** · It's very subtle, but I don't like greens in the stars souls. Let me find some other more greenish star. Maybe.

**27:47** · Nope.

**27:54** · Yeah, it can be seen a little bit of the color cast. just a tiny bit and in the background. So 30 is actually very very good value for this.

**28:12** · You can see the greens here. Also you have to find adjust your stars. The stars are the main part of the astro image. And many people disregard the stars as something that's in a way of the nebulas and stuff. And I think that's wrong. We have to adjust the stars and don't and don't remove them.

**28:46** · I like it. I really like it.

**28:50** · Let me apply and continue.

**28:55** · Okay. There is two things that I don't like. Now, um maybe when you looking when when we are looking the whole image, the the the core is maybe a tiny bit brighter than I would like to have because when we are zooming, we are just when we just seeing the core, it looks nice. But when we are zoom out maybe this part is a bit bright. So I will use again a a tiny bit of the highlight slider.

**29:31** · Just a tiny adjustment.

**29:35** · Not like this. Maybe I will go back to point 04. Not good.

**29:45** · 02.

**29:49** · Okay. Now I will highlight recovery.

**29:53** · Move to the left.

**29:57** · Before. After.

**30:00** · After after. Before. After.

**30:05** · Okay. I think I like this.

**30:09** · Maybe a tiny bit.

**30:12** · Before, after. Okay, I definitely like this.

**30:21** · We can clearly see now on the whole image the center of the stars because we have some yellows and some blues.

**30:31** · And that's looking very good.

**30:36** · I like it.

**30:38** · Great.

**30:41** · Let me apply and continue.

**30:45** · So this is the end my friend.

**30:48** · This is the final adjustment. We'll see the adjustments later. But I want to point out two things on one thing that is left that I don't like. We have some glow of the cutout star when we did the crop. I don't like that. And I don't like this star that is cropped almost in the middle and the fraction spies are visible. But when you look at the image from this point of view, it's not very actually this star is bugging me.

**31:20** · Not the glow of this stars very much. So if I crop, I will have problem. If I leave the the center, I will have problem with this star then. So I'll have to crop to this part \[music\] and we will lose some part of the image.

**31:42** · Should I sacrifice this stars for the better crop so we don't have an edge of the stars or should we leave it like this?

**31:58** · It will bug it will bug me the whole time. I will only see this star if I don't crop it. Uh I'm actually a maniac when it goes to the final touches. I will do the crop and see how it goes. We will compare the two. So I will in the end choose which is better. The final image is here.

### Before/After

**32:21** · This is the image after we stretch stretched it. Let us compare now.

**32:29** · Control page down. Before. After. Before.

**32:41** · After.

**32:44** · Before.

**32:46** · After.

**32:48** · All these subtle adjustments tend to have a big bigger effect in the end when you go before after on the image that you started with. So you can see the difference.

### Final Crop

**33:02** · Great. \[music\] And amazing.

**33:05** · Let's just try the crop. The last crop.

**33:10** · Let me use the dynamic crop again.

**33:14** · And I'll crop this star on the edge. I will use control.

**33:23** · Okay, we are still let's say in the middle of the cluster. I didn't have to crop this star. I do like it. Let me just zoom in to see where the crop will be. The glow is now gone. We see a bit of defraction spikes, but that's okay. And we have this defraction. Maybe a tiny bit more.

**33:57** · Okay, let's crop it. We will lose the astrometric solution, but we can repeat that part. Okay, click.

**34:07** · Yes.

**34:09** · Definitely better. Definitely better. We don't have this star anymore.

**34:16** · Okay, this is great. I love it.

### NoiseXterminator

**34:20** · For the final part, I will use some AI noise reduction.

**34:27** · When we have a preview in the lighthouse and it's on the regular preview, we actually don't see the noise that much because the image is on a smaller resolution. So, it tends to masks uh mask the the noise because it's resampled.

**34:49** · I didn't use the full uh image to see the noise. So you can see now it has some noise. Of course, it's not even remotely bad. It's actually very good. I can leave it at that. But I will use some noise exterminator here to improve it a bit. We have some color noise in the background. And the intensity of the noise will be on 50. I don't need much.

**35:19** · Two iterations and that's it. Let me apply that.

**35:25** · And it's done. Let me see the before.

**35:28** · After. Before.

**35:30** · After.

**35:32** · Before. After. Again. It's a subtle change. You don't see it when you zoom out of the image. Only the pixel peepers like me will see this.

**35:46** · We didn't erase all the data. You can clearly see that there is something in the background. It's not purely gray or black.

**35:58** · So that is it.

**36:00** · Great image. Hopefully \[music\] I will save this icons. You can save them.

**36:15** · Uh they will be available on my Patreon.

**36:18** · So you can download it and load it yourself into the \[music\] existing Pixite.

### Final Words

**36:24** · I will post the link if will upload this image to his gallery. So until then, see you in another one. Thank you. Bye.

**36:42** · \[music\] Heat.

**36:47** · \[music\] Heat.

**36:54** · \[music\]