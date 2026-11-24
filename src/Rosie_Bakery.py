import random
import pygame 
import sys

player_name= input ("Choose your name: ")

pygame.init()
screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()

box_color = (20, 20, 25)
border_color = (255, 255, 255)
text_color = (255, 255, 255)
font = pygame.font.Font(None, 32)

bakery = pygame.image.load("Bakery.png")
pantry = pygame.image.load("Pantry.png").convert()
player = pygame.image.load("player.png").convert_alpha()
player_x = 350
player_y = 250

current_bg = bakery







baked_items = ["brownie", "cookie", "muffin", "croissant"]

custom_order = random.choice(baked_items)

brownie_recipe = pygame.transform.scale(
    pygame.image.load("brownie_recipe.png").convert_alpha(), (140,140)
)

cookie_recipe = pygame.transform.scale(
    pygame.image.load("cookie_recipe.png").convert_alpha(), (140,140)
 )

muffin_recipe = pygame.transform.scale(
    pygame.image.load("muffin_recipe.png").convert_alpha(), (140,140)
 )

croissant_recipe = pygame.transform.scale(
    pygame.image.load("croissant_recipe.png").convert_alpha(), (140,140)
 )

recipe_cards = [
    {
        "name": "brownie",
        "img": brownie_recipe,
        "rect": pygame.Rect(60, 180, 140, 180),
    },
    {
        "name": "cookie",
        "img": cookie_recipe,
        "rect": pygame.Rect(240, 180, 140, 180)
    },
    {
        "name": "muffin",
        "img": muffin_recipe,
        "rect": pygame.Rect(420, 180, 140, 180)
    },
    {
        "name": "croissant",
        "img": croissant_recipe,
        "rect": pygame.Rect(600, 180, 140, 180),
    },
]







dialog_lines = [
    f"{player_name}: Hello! Welcome to Rosie's Bakery! What can I get you today?", 
    f"Customer: Hi! I want to order a {custom_order}", 
    f"{player_name}: Coming right up!",
    { "text": f"({player_name} heads into the pantry to gather ingredients)",
     "bg": pantry,
    },
    f"{player_name}: I'll need to pick the right recipe!",
]

current_line = 0
show_dialog = True
dialog_rect = pygame.Rect(50, 420, 700, 140)

def draw_dialog_box(surface, text):
    pygame.draw.rect(surface, box_color, dialog_rect, border_radius = 10)
    pygame.draw.rect(surface, border_color, dialog_rect, width = 3, border_radius = 10)

    text_surface = font.render(text, True, text_color)
    surface.blit(text_surface, (dialog_rect.x + 25, dialog_rect.y + 25))

feedback_text = "Click the correct recipe."
selected_recipe = None
fade_alpha = 255


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
       
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if show_dialog:
                current_line += 1
                if current_line >= len(dialog_lines):
                    show_dialog = False 
            elif selected_recipe is None:
                for card in recipe_cards:
                    if card["rect"].collidepoint(event.pos):
                        if card["name"] == custom_order:
                            selected_recipe = card
                            selected_recipe["rect"].topleft = (40,40)
                            feedback_text = (
                                f"You picked the right recipe!"
                                )
                        else:
                            feedback_text = (
                                f"Wrong recipe. Try again."
                            )


    if show_dialog:
        line_data = dialog_lines[current_line]

        if isinstance(line_data, dict):
            current_bg = line_data["bg"] 
            text_to_show = line_data["text"]

        else:
            text_to_show = line_data
    screen.blit(current_bg, (0,0))
    screen.blit(player, (player_x, player_y))

    if show_dialog:
        draw_dialog_box( screen, text_to_show)

    else:
        if selected_recipe is None:
            for card in recipe_cards:
                screen.blit(card["img"], card["rect"])
        else:
            if fade_alpha > 0:
                fade_alpha = max(0, fade_alpha-5)
                for card in recipe_cards:
                    if card != selected_recipe:
                        fading_img = card["img"].copy()
                        fading_img.set_alpha(fade_alpha)
                        screen.blit(fading_img, card["rect"])

            screen.blit(selected_recipe["img"], selected_recipe["rect"])

    
        draw_dialog_box(screen, feedback_text)


    pygame.display.flip()
    clock.tick(60)










