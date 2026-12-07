import random
import pygame 
import sys
import textwrap


player_name= input ("Choose your name: ")

pygame.init()
screen = pygame.display.set_mode((1920, 1080),  pygame.SCALED)
clock = pygame.time.Clock()

box_color = (20, 20, 25)
border_color = (255, 255, 255)
text_color = (255, 255, 255)
font = pygame.font.Font(None, 50)

def load_scaled(filename, size, alpha=True):
    img = pygame.image.load(filename)
    img = img.convert_alpha() if alpha else img.convert()
    return pygame.transform.scale(img, size)


bakery = load_scaled("Bakery.png", (1920, 1080), alpha=False)
pantry = load_scaled("Pantry.png", (1920, 1080), alpha=False)
player = load_scaled("player.png", (500, 800))
player_pos = (710, 140)


baked_items = ["brownie", "cookie", "muffin", "croissant"]

ingredients = {
    "brownie": ["butter", "sugar", "eggs", "flour", "cocoa powder"],
    "cookie":["butter", "sugar", "flour", "chocolate chips"],
    "muffin": ["flour", "sugar", "eggs", "chocolate chips", "milk"],
    "croissant": ["flour", "butter", "yeast", "milk"],    
}

all_ingredients = [
    "flour", "sugar", "butter", "eggs", "milk",
    "cocoa powder", "chocolate chips","yeast"
]

baked_images = {item: load_scaled(f"{item}_baked.png", (600, 600)) for item in baked_items}


bake_start_time = 0
bake_duration = 4000
show_dialog = True
dialog_rect = pygame.Rect(360, 760, 1200, 200)


def start_round():
    global custom_order, needed_ingredients,collected_ingredients, recipe_cards, pantry_items
    global dialog_lines, current_line, current_bg, feedback_text
    global selected_recipe, fade_alpha, game_stage

    custom_order = random.choice(baked_items)
    needed_ingredients = ingredients[custom_order]
    collected_ingredients = []

    recipe_cards = [
        {
            "name": item,
            "img": load_scaled(f"{item}_recipe.png", (260, 260)),
            "rect": pygame.Rect(260 + i * 360, 320, 280, 280),
        }
        for i, item in enumerate(baked_items)
    ]

    pantry_items = [
        {
            "name": name,
            "img": load_scaled(f"{name}.png", (200, 200)),
            "rect": pygame.Rect(520 + (i % 4) * 260, 220 + (i // 4) * 260, 200, 200),
        }
        for i, name in enumerate(all_ingredients)
    ]

    dialog_lines = [
        f"{player_name}: Hello! Welcome to Rosie's Bakery! What can I get you today?",
        f"Customer: Hi! I want to order a {custom_order}",
        f"{player_name}: Coming right up!",
        {
            "text": f"({player_name} heads into the pantry to gather ingredients)",
            "bg": pantry,
        },
        f"{player_name}: I'll need to pick the right recipe!",
    ]

    current_line = 0
    current_bg = bakery
    feedback_text = "Click the correct recipe."
    selected_recipe = None
    fade_alpha = 255
    game_stage = "dialog"

def draw_dialog_box(surface, text):
    pygame.draw.rect(surface, box_color, dialog_rect, border_radius = 10)
    pygame.draw.rect(surface, border_color, dialog_rect, width = 3, border_radius = 10)
    lines = textwrap.wrap(text, width=70)

    for i, line in enumerate(lines):
        text_surface = font.render(line, True, text_color)
        surface.blit(text_surface, (dialog_rect.x + 25, dialog_rect.y + 25 + (i * 45)))

def draw_recipes(surface, cards, chosen_card, alpha):
    for card in cards:
        if chosen_card is None or card == chosen_card:
            surface.blit(card["img"], card["rect"])
        elif alpha > 0:
            card["img"].set_alpha(alpha)
            surface.blit(card["img"], card["rect"])
    
def draw_pantry_items(surface, items, collected):
    for item in items:
        if item["name"] not in collected:
            surface.blit(item["img"], item["rect"])

def main(): 
    global custom_order, needed_ingredients,collected_ingredients, recipe_cards, pantry_items
    global dialog_lines, current_line, current_bg, feedback_text
    global selected_recipe, fade_alpha, game_stage
    start_round()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_stage =="dialog":
                    current_line += 1
                    if current_line < len(dialog_lines):
                        line_data = dialog_lines[current_line]
                        if isinstance(line_data, dict):
                            current_bg = line_data["bg"]
                    else:
                        game_stage = "pick_recipe"
          
                elif game_stage == "pick_recipe":
                    for card in recipe_cards:
                        if card["rect"].collidepoint(event.pos):
                            if card["name"] == custom_order:
                                selected_recipe = card
                                selected_recipe["rect"].topleft = (200, 150)
                                items_list = ", ".join(ingredients[custom_order])
                                game_stage = "gather_ingredients"
                                feedback_text = (
                                    f"You picked the right recipe!"
                                    f" Get the: {items_list}"
                                )
                            else:
                                feedback_text = (
                                    f"Wrong recipe. Try again."
                            )
                elif game_stage == "gather_ingredients":
                    for item in pantry_items:
                        if item["rect"].collidepoint(event.pos) and item["name"] not in collected_ingredients:
                            if item["name"] in needed_ingredients:
                                collected_ingredients.append(item["name"])
                                feedback_text = f"You got the {item[ "name"]}."
                                if len(collected_ingredients) == len(needed_ingredients):
                                    game_stage = "baking"
                                    bake_start_time = pygame.time.get_ticks()
                                    feedback_text = f"Baking {custom_order} in progress..."
                            else:
                                feedback_text = f"You don't need {item['name'].replace('_', ' ')} for a {custom_order}."

                elif game_stage == "done":
                    start_round()


        if selected_recipe is not None and fade_alpha > 0:
            fade_alpha = max(0, fade_alpha - 15)

        if game_stage == "baking":
            if pygame.time.get_ticks() - bake_start_time >= bake_duration:
                game_stage = "done"
                current_bg = bakery
                feedback_text = f"Here's your {custom_order}!"

        screen.blit(current_bg, (0,0))
        if current_bg == bakery:
            screen.blit(player, player_pos)

        if game_stage == "dialog":
            line_data = dialog_lines[current_line]
            text_to_show = line_data["text"] if isinstance(line_data, dict) else line_data
            draw_dialog_box(screen, text_to_show)

        elif game_stage == "pick_recipe":
            draw_recipes(screen, recipe_cards, selected_recipe, fade_alpha)
            draw_dialog_box(screen, feedback_text)

        elif game_stage == "gather_ingredients":  
            draw_recipes(screen, recipe_cards, selected_recipe, fade_alpha)
            if fade_alpha == 0:
                draw_pantry_items(screen, pantry_items, collected_ingredients)
            draw_dialog_box(screen, feedback_text)


        elif game_stage == "baking":
            draw_dialog_box(screen, feedback_text)

        elif game_stage == "done":
            treat_img = baked_images[custom_order]
            treat_rect = treat_img.get_rect(center=(960, 480))
            screen.blit(treat_img, treat_rect)
            draw_dialog_box(screen, feedback_text)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()






