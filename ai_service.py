import uuid
import torch
from diffusers import StableDiffusionImg2ImgPipeline
from PIL import Image

model_id = "runwayml/stable-diffusion-v1-5"

pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
    model_id,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
)

pipe = pipe.to("cuda" if torch.cuda.is_available() else "cpu")


def generate_image(prompt, outfit_path, reference_path):

    init_image = Image.open(reference_path).convert("RGB")
    init_image = init_image.resize((768, 768))

    result = pipe(
        prompt=prompt,
        image=init_image,
        strength=0.75,
        guidance_scale=7.5
    ).images[0]

    output_path = f"outputs/generated/{uuid.uuid4()}.png"
    result.save(output_path)

    return f"http://127.0.0.1:8000/{output_path}"