# Lesson 1 narration

## Welcome

### 00:00 `open`

0. This is the storm drain system under part of Davis, California. It has 132 pipes, and every one of them came out of a HEC-RAS model.
1. Nobody drew this by hand. An AI agent read the geometry file, lined it up with the terrain, and wrote the program you are looking at.
2. Then it checked every pipe, and found eight that slope uphill.
3. In this course, you will learn to direct that kind of work on your own HEC-RAS models, using ChatGPT. And you do not need to be a programmer to do it.

### 00:33 `title`

0. Welcome to LLMs for HEC-RAS Users. LLM stands for large language model. That is the kind of AI behind ChatGPT.
1. This is lesson one. We will get your computer set up, take a first look at ChatGPT, and see what it can do with real engineering files.

### 00:54 `agenda`

0. Here is the plan for this lesson.
1. First, what you need: a Windows computer, HEC-RAS, and a ChatGPT subscription.
2. Second, we download the course folder from GitHub, run the setup, and look at what is inside.
3. Third, we install the ChatGPT desktop app, learn where things are, and connect it to the course folder.
4. Fourth, we give it some work. We start with something simple, and finish with two examples that show why this is worth your time.
5. And last, we compare the models you can choose from, how capable they are, and what they cost.
6. You can follow along and pause as you go, or watch it through once and then come back to do the steps.

## What you need

### 01:37 `need`

0. Let us start with what you need.
1. You need a 64-bit Windows computer. HEC-RAS is a Windows program, so the whole course is built around Windows.
2. You need HEC-RAS version 7.0.1. The exact version matters, and we will come back to that in a moment.
3. You need a paid ChatGPT plan. The Plus plan is twenty dollars a month, and that is the minimum we recommend for following along. If you already have a higher plan, or one through your company, that can work too.
4. And you need an internet connection, and permission to install software. If this is a work computer, check with your IT group before you start.
5. You do not need to install Python yourself. You do not need Git. And you do not need any coding experience. The setup takes care of the technical pieces.

## Install HEC-RAS 7.0.1

### 02:30 `hec`

0. Here is the download page on the HEC website. At the time of this recording, the big download at the top is version 7.0.2. That is not the one we want.
1. The course models were run and checked in 7.0.1, and the course tool looks for that version. If it finds a different one, it stops.
2. So scroll down, past the example projects, to the box called HEC-RAS Archived Versions. The list is closed at first. Click Archived Versions to open it.
3. The first item is the HEC-RAS 7.0.1 Setup Package. Download that one, and run the installer.
4. If you already have other versions of HEC-RAS, you can leave them alone. Each version installs in its own folder.
5. When the installation finishes, open HEC-RAS 7.0.1 once. Accept the terms, get through any first time messages, and close it. Now it is ready for the course.

## Download the course folder

### 03:30 `github`

0. Next, the course folder. It lives on GitHub. GitHub is a website where people share code and keep track of changes to it. For this course, think of it as a download page.
1. The address is on the screen, and there is a link next to this video. You do not need a GitHub account.
2. Find the green button that says Code, and click it.
3. At the bottom of that little menu, choose Download ZIP. Your browser saves the file, usually in your Downloads folder.
4. If you already use Git, you can clone the repository instead. If that sentence means nothing to you, that is fine. Download the ZIP.

### 04:10 `extract`

0. Now open your Downloads folder. A ZIP file is a package, and you need to unpack it before anything inside will run properly.
1. Right-click the ZIP file, and choose Extract All.
2. Windows asks where to put the files. Use a short location near the top of your C drive. In this lesson, we use C, HECRAS-Course.
3. There are two rules for this location. First, keep the path short. The setup accepts 80 characters or fewer, because some of the Python files have long names, and Windows has limits.
4. Second, keep it out of OneDrive. OneDrive tries to sync files while programs are still writing them, and that causes problems. On many computers, the Desktop and Documents folders are inside OneDrive, so avoid those too.
5. When it finishes, open the folder. You may see another folder with the same name inside it. Keep going until you see two files, called Setup Course and Run Models. That is the course folder.

## Run the setup

### 05:12 `setup`

0. Double-click Setup Course. A black window opens with white text. That is normal. Leave it open and let it work.
1. Windows may show a warning, because this is a script that came from the internet. Check that the file is the one from the course folder, and then choose to run it.
2. Here is what the setup does. First, it looks for Python 3.13 on your computer. Python is the programming language that ChatGPT will use to build tools for you. If you do not have the right version, setup downloads it from the official Python site and installs it for your user account.
3. Next, it creates a private Python environment inside the course folder, and installs a fixed set of libraries for reading HEC-RAS files, working with maps, and making plots. Everyone in the course gets the same versions, so what works in the lesson should work for you.
4. Then it downloads two HEC-RAS example models, called Beaver Creek and Davis, and checks that the files arrived intact.
5. On our test computer, this took about four minutes. Yours may take longer, depending on your internet connection.
6. Wait until you see this line: SETUP COMPLETE. Next, open Run Models. If you see SETUP FAILED instead, read the message above it. It tells you what went wrong and where the log file is. The most common causes are a long path and a OneDrive folder.

### 06:40 `run`

0. Now double-click Run Models. This is the real test. It uses your copy of HEC-RAS to run both models, and then it checks the results.
1. It does not touch the original model files. It makes a complete copy of each model, and runs the copy. We will follow that rule for the whole course.
2. Beaver Creek is a small steady flow model with one bridge. It takes a few seconds.
3. Davis is the storm drain system you saw at the start. It is an unsteady model with a pipe network, so it takes a few minutes. On our test computer, both models together took about five minutes.
4. When it is done, it prints the location of a file called FIRST_RUN_RESULTS. Open it, and look for the word PASS.
5. The file also lists where the working copies are. Open those projects in HEC-RAS and look at the results yourself. Check a profile plot for Beaver Creek, and a hydrograph for Davis.
6. And please notice the last line in that file. These checks do not establish engineering validity. A program that runs without errors is not the same as a model that is right. You are still the engineer.

## What is in the folder

### 07:51 `tour`

0. While you have the folder open, let us look at what is inside. You do not need to memorize this, but three of these folders matter in every lesson.
1. The first is data. It holds the original HEC-RAS models. Treat it as read only. We never edit it, and we never run a model in there.
2. The second is work. When we want to change or run a model, we copy it here first. If something goes wrong, delete the copy and start again.
3. The third is outputs. Tables, plots, reports, and log files go here.
4. So remember it this way. Data is the original, work is the copy, and outputs are the results. The other folders support those. Scripts holds the Python tools for the lessons, docs holds the written instructions, and tests holds checks for the tools.
5. The folder called dot venv is the private Python environment that setup created. Leave it alone.
6. And then there is a file called AGENTS dot M D. This one is worth opening.

### 08:54 `agents`

0. AGENTS dot M D is a plain text file. It holds written instructions for the AI. When you work in this folder with Codex, which is part of the ChatGPT app, it reads this file before it starts.
1. It says, for example, that everything in the data folder is source material, and must not be changed.
2. It says to be clear about units and coordinate systems before calculating anything.
3. It says to stop with a useful message when something fails, and never to make up values.
4. And it says to report what was checked, and what was not.
5. Think of it as the instructions you would give a new engineer on their first day. Later in the course, you will write your own for your own projects.
6. One caution. These are instructions, not a lock on the door. An AI can still make a mistake, so keep a backup of any model you care about.

## Get the ChatGPT desktop app

### 09:49 `plan`

0. Now for ChatGPT. You may have used it already in a web browser. For this course, we use the desktop app, and there is a good reason for that.
1. In the browser, ChatGPT works with what you type and what you upload. If you upload a file, it gets a copy.
2. The desktop app can work directly with the folders on your computer, if you allow it. It can open your files, create new ones, and run programs.
3. For HEC-RAS work, that is a big difference. A model is not one file. It is a project file, geometry, flow, plans, terrain, and results, and they all refer to each other. You do not want to upload all of that one piece at a time.

### 10:32 `install`

0. First, the plan. Go to chatgpt dot com, sign in or create an account, and upgrade to Plus. That is twenty dollars a month.
1. The free plan includes only limited access to these tools, and you would likely run out in the middle of a lesson.
2. Plus includes the more capable models, and more room to use them. There is still a usage limit that resets over time. If you reach it, you wait for the reset. You can check it in the app, under Settings, and then Usage.
3. Next, the app. Go to chatgpt dot com slash download, and choose the Windows version. It installs through the Microsoft Store.
4. Open the app, and sign in with the same account you used for your subscription.

## A tour of the app

### 11:18 `app_tour`

0. This is a simplified drawing of the app. The real one has more buttons, and the layout changes from time to time, but the main parts are the same.
1. The most important part is this box at the bottom. This is where you type. What you type is called a prompt. Press Enter, or click the arrow, to send it.
2. The answers appear above it, in the middle of the window. You can reply, ask for a change, or ask a follow-up question, and it remembers what was said earlier in that chat.
3. On the left is your list of projects and past chats. New Chat starts a fresh one. It is a good habit to start a new chat for each new task, so old details do not confuse the new work.
4. At the top left is a menu that switches between two views.
5. The ChatGPT view is for everyday questions, writing, and research.
6. The Codex view is made for working in a folder on your computer. The name suggests it is only for programmers. Do not let that put you off. It is the same app and the same account, and you still type in plain English.
7. For most of this course, we will work in the Codex view, because we are working with files.

## Connect the course folder

### 12:31 `project`

0. Now let us connect the app to the course folder. The app calls this a project. A local project gives ChatGPT access to a folder on your computer, and keeps the chats about it together.
1. Make sure you are in the Codex view. Then add a new project. In the Windows app, you can also press Control and O.
2. Windows asks you to pick a folder. Go to the C drive, choose HECRAS-Course, and select it. Pick the folder that has Setup Course and AGENTS dot M D directly inside it, not the folder above it.
3. The project now appears on the left. When you start a chat inside this project, ChatGPT starts in that folder, and it picks up the instructions in AGENTS dot M D.
4. If you ever need to change the folder, open the menu on the project, and choose Edit Project.
5. One thing can be confusing. On the ChatGPT website, there is also something called a project. That kind keeps chats and uploaded files together, but it does not reach into the folders on your computer. For this course, you want a local project, in the desktop app.

### 13:40 `perms`

0. Before we give it work, look at one more control. Just below the message box is the permissions setting. It decides when ChatGPT has to stop and ask you.
1. Ask for Approval means it asks before it edits files outside your project, or uses the internet. This is what we suggest while you are learning. You see each request, and you learn what it is doing.
2. Approve for Me sends those requests to an automatic reviewer, and only stops for the ones that look risky. At the moment this is the default, so you may need to change it.
3. Full Access removes the limits. It can use the internet, and any file on your computer. You do not need that for this course, so leave it off.
4. Notice what this means. Even with Ask for Approval, it can create and change files inside the project folder without asking. That is another reason we keep originals and copies in separate folders.
5. When it does ask, read the request. If you do not understand it, say so. Ask it to explain what the command does before you say yes.

### 14:47 `privacy`

0. One important point about privacy. The app works with files on your computer, but the thinking happens on OpenAI's servers. When ChatGPT reads a file to answer you, that content is sent over the internet.
1. The course models are public, so there is no problem here. For client work, check your contract and your company's policy first. Look at the data controls in your ChatGPT settings too, and never give it passwords.

## First examples

### 15:17 `ex1`

0. Time to try it. Everything from here on uses examples that were prepared ahead of time by an AI agent, using the prompts you see and the real course files. The app screens are drawings. When you run these prompts yourself, the wording and the look of the results will be different.
1. The first one is simple. We point ChatGPT at a folder, and ask what is in it.
2. Here is the prompt. Look in this folder and explain what each file is for. Do not change anything. Then we give it the folder path.
3. Send it, and watch. You will see it list the files, open them, and read them. This is what people mean by an agent. It does not answer from memory. It takes steps, looks at what it finds, and decides what to do next.
4. And here is the answer. It is a steady flow model with 14 cross sections and one bridge. There are three flow profiles: a 25-year flow, a 100-year flow, and the flood of May 1974, at 14,000 cubic feet per second.
5. It even found an old aerial photo of the bridge, sitting in the project folder.
6. Think about the last time someone handed you a model with no notes. This is a very good first question to ask.

### 16:33 `path`

0. How do you get a folder path? In File Explorer, right-click any folder, and choose Copy as Path. Then paste it into your prompt.
1. This also works for folders outside the project. Say you have a model in a different place on your C drive. Paste the path, and tell ChatGPT what you want to know. The app may ask for your permission first.
2. If you plan to do a lot of work in that folder, add it as its own project.

### 17:01 `ex2`

0. Reading is useful, but it can also make things. Let us ask for a plot.
1. Plot the cross section just upstream of the bridge. Add the observed May 1974 water level from the flow file. Label the units. Save the plot in outputs.
2. Look at how that prompt is built. It says what to make, where the data comes from, how it should be labeled, and where to put it. That is most of what good prompting is.
3. Behind the scenes, it writes a short Python program, runs it, and checks the picture. You do not have to read the program, but it is there if you want to.
4. If the first attempt fails, it usually reads the error message and tries again.
5. Here is the ground line at river station 5.41. You can see the channel, and the wide floodplain on both sides.
6. And here is the water level that was observed in 1974, at 217.8 feet. Almost all of this cross section was under water.
7. Now you check it. Open the same cross section in HEC-RAS, and compare. That takes one minute, and it is how you build trust in the tool.

### 18:12 `followup`

0. You will rarely get exactly what you want the first time, and that is fine. You do not need to start again. Just reply in the same chat.
1. For example: Shade the area below the water level. Mark the left and right bank stations.
2. It still has the plot, the program, and the conversation, so it changes only what you asked for. And here is the new version.
3. You can also reply with a question. Which file did the water level come from? The answer is the flow file, and now you know where to check it.
4. If you see it going in the wrong direction, you do not have to wait. Press the stop button, and tell it what to do instead.
5. And you can ask for an explanation at your own level. Explain it like I know HEC-RAS, but not Python. That is a perfectly good prompt. Nobody is grading you on how you write it.

## Example: a model you can fly through

### 19:04 `davis_prompt`

0. Those were warm-ups. Now let us give it a job that would take most of us days.
1. Build a 3D viewer I can open in my browser. Use the Davis geometry file and terrain. Show the ground, every pipe, and every node.
2. Let me turn it, zoom, and fade the ground. Then check every pipe for an uphill slope, and highlight what you find.
3. That is one prompt. Think about what is hiding inside it.
4. It has to find the pipe network inside an HDF file, and work out which table holds the inverts. It has to read the terrain, and line up the coordinates. It has to write a 3D graphics program. And then it has to do a quality check on 132 pipes.
5. You do not tell it those steps. It works them out, and that is the agent part. Here is the result.

### 19:55 `davis_clip`

0. This is the ground surface around Davis, straight from the model terrain. The land is very flat, so the heights are stretched 25 times to make them visible. You can see the street pattern in the surface.
1. Now fade out the ground, and there is the storm drain network underneath. It is about 15 miles of pipe. The thicker, lighter pipes are the large trunk lines, up to six feet across. The thin blue ones are the small branches.
2. The white posts are the manholes and inlets. Each one runs from the bottom of the structure up to the ground surface.
3. Everything drains toward this orange box. That is the pump station, next to the deepest structure in the system, which is about 26 feet deep.
4. And here is the most useful part. It checked every pipe, and marked eight in orange. In those eight, the downstream end is higher than the upstream end.
5. The largest is pipe 64, which rises about six tenths of a foot over 489 feet. Three of the others rise by a tenth of a foot or less.
6. Is that a mistake in the model? Maybe, or maybe not. Pipes settle, and surveys have errors. Sometimes a pipe really was built that way.
7. ChatGPT cannot tell you which it is. But it can hand you a list of eight pipes to look at, instead of 132. That is the kind of help we are after.

## Example: from a question to a flood study

### 21:23 `gauge_prompt`

0. One more. This time, the data is not even on your computer.
1. The Beaver Creek model includes a flood from May 1974. So we ask ChatGPT to find a stream gauge in that area with a long record, download the annual peak flows, and estimate the 2-year to 500-year floods.
2. And we add one more sentence at the end. Tell me what you are not sure about. That is one of the most useful things you can put in a prompt.
3. It finds the Tangipahoa River at Robert, Louisiana, and gets the record directly from the U.S. Geological Survey. It reads 87 years of annual peaks, fits a log-Pearson type 3 distribution, and draws the results.

### 22:08 `gauge_chart`

0. Here is the record.
1. Each bar is the largest flow in one year, from 1939 to 2025. In most years, the peak is below 25,000 cubic feet per second.
2. Then look at 2016. In August of that year, this river reached 120,000 cubic feet per second. The next largest peak, in 1983, was 85,000.
3. And here is 1974. The peak that year came on May 23rd. The timing fits the flood in the Beaver Creek model, but the same month does not prove it was the same storm. That is something you would check.

### 22:51 `gauge_table`

0. Now the interesting question. How much does that one flood change the answer?
1. Without 2016, the estimate for the 100-year flood is about 59,000 cubic feet per second. With 2016 included, it is close to 74,000.
2. One storm moved the 100-year estimate by about 25 percent. And even with it included, the 2016 flood is larger than the estimated 500-year flood.
3. To be clear, you would not leave out a real flood in a real study. This comparison just shows how sensitive the answer is.
4. It also told us what it is not sure about. This is a simple fit. It does not use a regional skew, or the full federal method, known as Bulletin 17C. It is a quick look, not a design value.
5. But think about how you got there. You started with a question, and you ended with data, a plot, a comparison, and a list of things to check. You did not have to look up a single web address.

### 23:56 `ideas`

0. Now think about your own week. Where do you spend time on work that is slow, but not really difficult?
1. Comparing two plans, and writing down what changed.
2. Pulling the maximum water surface at forty cross sections into a spreadsheet.
3. Going through the computation messages, looking for the ones that matter.
4. Turning results into figures for a report, all in the same style.
5. Or building a small tool that you and your coworkers can use again and again. We will do work like this in the lessons ahead.

## Choosing a model

### 24:29 `picker`

0. The last topic is a setting you will see every day: which model you use, and how hard it thinks.
1. ChatGPT is the app. The model is the engine inside it. You can choose from several, using the control in the message box.
2. Click it, and you can change two things. One is the model.
3. The other is the reasoning effort. This is how much thinking the model does before it answers. The names go from Light, through Medium and High, to Extra High. Some plans and models show more levels, or fewer.
4. Higher effort usually gives better results on hard problems. But it is slower, and it uses up more of your allowance.
5. You can change both at any time, even in the middle of a chat. If an answer is weak, turn up the effort and ask again.

### 25:18 `index`

0. So how do the models compare? There is an independent company called Artificial Analysis that tests AI models and publishes the results.
1. Their Intelligence Index combines nine tests, covering coding, science, and professional work, into one score. Higher is better. These are the scores on December 31st, 2026, with each model at its highest effort.
2. GPT-6.3 Astra is the most capable of these four. It scores 61.
3. GPT-6.2 Sol scores 54.
4. GPT-6.1 Terra scores 47.
5. And GPT-6 Luna, the small and fast one, scores 24.
6. Now look at the price. When companies build software on these models, they pay per token. A token is a small piece of text. We will explain tokens properly in the next lesson. For now, just compare the numbers. Prices are for one million tokens. Input is what the model reads, and output is what it writes.
7. Astra costs 8 dollars for input, and 40 for output. Sol is 2 and 10. Terra is 1 and 5. And Luna is 10 cents for input, and 50 cents for output.
8. So for the same amount of output, Astra costs 80 times as much as Luna, and four times as much as Sol.
9. That is the general pattern. The big models at the leading edge, often called frontier models, cost more to run than the smaller ones.

### 26:53 `effort`

0. Effort matters too. Here are the same four models, from low effort on the left to maximum effort on the right.
1. Every line goes up. More thinking gives a better score, for all four of them.
2. And look at this. Astra at medium effort gets the same score as Sol at maximum effort.
3. And Sol at high effort scores better than Terra at maximum. So the most expensive setting is not always the one you need.
4. There is a cost in time as well. In these tests, Astra took a little over one minute per task at low effort, and almost 18 minutes at maximum.
5. One caution. No single score tells you how well a model does hydraulics. None of these nine tests is about HEC-RAS. Use the index as a rough guide, and judge by the work you get.

### 27:43 `choose`

0. Now, do you pay those token prices? With a ChatGPT subscription, no. You pay the monthly price, and you get a usage allowance.
1. But the choice still matters, because models use up the allowance at different rates. OpenAI's own estimate for the Plus plan is 18 to 150 messages with Astra in five hours, and 350 to 3,000 with Luna.
2. Here is a simple way to choose. Start with Sol, at medium effort. OpenAI recommends Sol for most tasks, and it is what we suggest for this course.
3. Move up to Astra when a job is complicated, like the 3D viewer, or when Sol gets stuck.
4. Move down to Luna for small, repetitive jobs, like renaming files or reformatting a table.
5. Terra is in between. OpenAI suggests it for work with images, such as charts and screenshots.
6. Model names and prices change quickly. By the time you watch this, there may be new ones. The idea stays the same. Match the model to the difficulty of the job.

## Good habits and next steps

### 28:52 `habits`

0. Before we finish, here are four habits that will save you trouble.
1. One. Say what you want, where the data is, and where the result should go.
2. Two. Work on copies. Keep your original models somewhere the AI has no reason to touch.
3. Three. Ask for evidence. Which file did this number come from? What are the units? What did you not check?
4. Four. Check the result yourself, in HEC-RAS. AI can be wrong, and it can sound very sure of itself when it is. Your name goes on the work, not the name of the software.

### 29:25 `homework`

0. Here is what to do before the next lesson.
1. Install HEC-RAS 7.0.1, and download the course folder.
2. Run Setup Course, then Run Models, and make sure you see PASS.
3. Install the ChatGPT desktop app, and add the course folder as a local project.
4. Then try your first prompt. Ask it to explain the files in the Beaver Creek folder, without changing anything. The prompt is on the screen, so pause and copy it.
5. If something does not work, you now have a good helper. Paste the error message into ChatGPT, and ask what it means.

### 30:04 `end`

0. In lesson two, we look at how a large language model works: what a token is, why these models are so good with language and code, and why they sometimes make things up. Once you know that, you will get much better results from them.
1. Thanks for watching. Get your setup done, try that first prompt, and we will see you in the next lesson.
