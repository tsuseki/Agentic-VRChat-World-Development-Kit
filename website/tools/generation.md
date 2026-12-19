# Generation

![A row of images: a painted jungle scene with a stone head, a picture of the stone head alone, four views of the finished 3D model, and the model beside a small wooden figure](img/generation-concept-to-model.jpg)
/// caption
From picture to model, for a jungle statue on Crescent Lagoon. Left to right: the picked concept, the reference view, the resulting model from four sides, the model beside a 1.4 m figure. A generated model still goes through the model gate.
///

The agents make images and some models with generation services. The kit never ties you to one product. It has four generation tools, and you decide with the agent which service runs behind each.

| Tool | Makes | Used for |
|---|---|---|
| Image generation | a picture from a text description | concept art, references, texture sheets |
| Image editing | a picture from text plus reference pictures | keeping a style, an object or an outfit the same across images |
| Image to 3D | a 3D model from one picture, or from front, left, back and right views | statues, animals, pillows, rocks: things that need sculpting |
| Blender | whatever a modelling script builds | every custom prop and building shell. Blender runs in the background, without a window |

## Choosing the services

During setup the agent asks which services you already pay for and writes your choice into your personal settings, which never leave your machine. Each tool takes a list in order of preference: the first service that works is used. Put the best one you pay for first and a free one after it, so work goes on when a service is down or out of credit.

| Tool | Paid services | Free fallback |
|---|---|---|
| Image generation | OpenAI (GPT Image), Google Gemini, an image tool built into your agent, a subscription program you already have | ComfyUI on your own graphics card |
| Image editing | OpenAI, Google Gemini, an image tool built into your agent | ComfyUI on your own graphics card |
| Image to 3D | Tripo, Meshy, a 3D tool built into your agent, a web studio you use by hand | a local model on a large graphics card |
| Blender | none | Blender 4.2 or newer, required |

To change your choice later, tell the agent:

```text
Use Gemini for concept art from now on, and ComfyUI only when it fails.
```

## You stay in control of cost

- **Approval before spending.** A service that charges per use can be set to stop and ask you before each generation. The agent then asks you to approve it and runs it only after you say yes. Image to 3D is the usual one to set this way.
- **Nothing silently switches.** When every service on the list fails, the agent tells you. It does not quietly use something else.
- **A different service draws differently.** The agent notes which service made each image, because a fallback draws in another style.
- **Paid work is not paid twice.** When a slow 3D generation times out, the agent fetches the finished result later instead of ordering it again.

## When you make it by hand

Some services only work in a web page you are signed in to, such as a web 3D studio on a subscription. The agent then tells you what to make, where, and where to save the result. It picks up from there.

## For the details

The tool settings, the supported services and their keys are documented for the agents in the kit repository: [docs/tools.md on GitHub](https://github.com/tsuseki/Agentic-VRChat-World-Development-Kit/blob/main/docs/tools.md).
