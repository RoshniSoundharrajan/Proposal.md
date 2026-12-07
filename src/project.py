import random
import sys
import textwrap
import pygame

# Constants (safe to keep at the top level)
BOX_COLOR = (20, 20, 25)
BORDER_COLOR = (255, 255, 255)
TEXT_COLOR = (255, 255, 255)
DIALOG_RECT = pygame.Rect(360, 760, 1200, 200)
BAKE_DURATION = 4000

BAKED_ITEMS = ["brownie", "cookie", "muffin", "croissant"]
INGREDIENTS = {
    "brownie": ["butter", "sugar", "eggs", "flour", "cocoa powder"],
    "cookie": ["butter", "sugar", "flour", "chocolate chips"],
    "muffin": ["flour", "sugar", "eggs", "chocolate chips", "milk"],
    "croissant": ["flour", "butter", "yeast", "milk"],
}
ALL_INGREDIENTS = [
    "flour",
    "sugar",
    "butter",
    "eggs",
    "milk",
    "cocoa powder",
    "chocolate chips",
    "yeast",
]


def load_scaled(filename, size, alpha=True):
    img = pygame.image.load(filename)
    img = img.convert_alpha() if alpha else img.convert()
    return pygame.transform.scale(img, size)


def draw_dialog_box(screen, font, text):
    pygame.draw.rect(screen, BOX_COLOR, DIALOG_RECT, border_radius=15)
    pygame.draw.rect(screen, BORDER_COLOR, DIALOG_RECT, 4, border_radius=15)
    wrapped = textwrap.wrap(text, width=55)
    for i, line in enumerate(wrapped):
        txt_surf = font.render(line, True, TEXT_COLOR)
        screen.blit(
            txt_surf, (DIALOG_RECT.x + 40, DIALOG_RECT.y + 35 + i * 50)
        )


def start_round(player_name, bakery_bg):
    custom_order = random.choice(BAKED_ITEMS)
    needed_ingredients = INGREDIENTS[custom_order]
    collected_ingredients = []

    recipe_cards = [
        {
            "name": item,
            "img": load_scaled(f"{item}_recipe.png", (260, 260)),
            "rect": pygame.Rect(260 + i * 360, 320, 280, 280),
        }
        for i, item in enumerate(BAKED_ITEMS)
    ]

    pantry_items = [
        {
            "name": name,
            "img": load_scaled(f"{name}.png", (180, 180)),
            "rect": pygame.Rect(
                320 + (i % 4) * 340, 240 + (i // 4) * 280, 180, 180
            ),
        }
        for i, name in enumerate(ALL_INGREDIENTS)
    ]

    dialog_lines = [
        f"Welcome to the bakery, {player_name}!",
        f"A customer just ordered a {custom_order}.",
        "Click the matching recipe card to get started!",
    ]

    # Return the round state as a dictionary instead of using globals
    return {
        "custom_order": custom_order,
        "needed_ingredients": needed_ingredients,
        "collected_ingredients": collected_ingredients,
        "recipe_cards": recipe_cards,
        "pantry_items": pantry_items,
        "dialog_lines": dialog_lines,
        "current_line": 0,
        "current_bg": bakery_bg,
        "feedback_text": "",
        "selected_recipe": None,
        "game_stage": "dialog",
    }


def main():
    player_name = input("Choose your name: ")

    pygame.init()
    screen = pygame.display.set_mode((1920, 1080), pygame.SCALED)
    pygame.display.set_caption("Bakery Game")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 50)

    # Load Assets
    bakery = load_scaled("Bakery.png", (1920, 1080), alpha=False)
    pantry = load_scaled("Pantry.png", (1920, 1080), alpha=False)
    player = load_scaled("player.png", (500, 800))
    player_pos = (710, 140)
    baked_images = {
        item: load_scaled(f"{item}_baked.png", (600, 600))
        for item in BAKED_ITEMS
    }

    bake_start_time = 0
    state = start_round(player_name, bakery)

    # Main Game Loop
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                stage = state["game_stage"]

                if stage == "dialog":
                    state["current_line"] += 1
                    if state["current_line"] >= len(state["dialog_lines"]):
                        state["game_stage"] = "recipe"

                elif stage == "recipe":
                    for card in state["recipe_cards"]:
                        if card["rect"].collidepoint(mouse_pos):
                            if card["name"] == state["custom_order"]:
                                state["selected_recipe"] = card["name"]
                                state["current_bg"] = pantry
                                state["feedback_text"] = (
                                    f"Great! Now collect: {', '.join(state['needed_ingredients'])}"
                                )
                                state["game_stage"] = "pantry"
                            else:
                                state["feedback_text"] = (
                                    f"Wrong recipe! The customer wants a {state['custom_order']}."
                                )

                elif stage == "pantry":
                    for item in state["pantry_items"]:
                        if item["rect"].collidepoint(mouse_pos):
                            name = item["name"]
                            if (
                                name in state["needed_ingredients"]
                                and name not in state["collected_ingredients"]
                            ):
                                state["collected_ingredients"].append(name)
                                count = len(state["collected_ingredients"])
                                total = len(state["needed_ingredients"])
                                state["feedback_text"] = (
                                    f"Added {name}! ({count}/{total})"
                                )

                                if count == total:
                                    state["current_bg"] = bakery
                                    bake_start_time = pygame.time.get_ticks()
                                    state["game_stage"] = "baking"
                            elif name in state["collected_ingredients"]:
                                state["feedback_text"] = (
                                    f"You already grabbed {name}!"
                                )
                            else:
                                state["feedback_text"] = (
                                    f"{name.capitalize()} isn't in this recipe!"
                                )

                elif stage == "done":
                    state = start_round(player_name, bakery)

        # Drawing
        screen.blit(state["current_bg"], (0, 0))
        stage = state["game_stage"]

        if stage == "dialog":
            screen.blit(player, player_pos)
            draw_dialog_box(
                screen, font, state["dialog_lines"][state["current_line"]]
            )

        elif stage == "recipe":
            for card in state["recipe_cards"]:
                pygame.draw.rect(
                    screen, BOX_COLOR, card["rect"], border_radius=12
                )
                pygame.draw.rect(
                    screen, BORDER_COLOR, card["rect"], 3, border_radius=12
                )
                screen.blit(
                    card["img"], (card["rect"].x + 10, card["rect"].y + 10)
                )
            if state["feedback_text"]:
                draw_dialog_box(screen, font, state["feedback_text"])

        elif stage == "pantry":
            for item in state["pantry_items"]:
                if item["name"] not in state["collected_ingredients"]:
                    screen.blit(item["img"], item["rect"].topleft)
            draw_dialog_box(screen, font, state["feedback_text"])

        elif stage == "baking":
            elapsed = pygame.time.get_ticks() - bake_start_time
            draw_dialog_box(
                screen, font, f"Baking your {state['custom_order']}..."
            )
            if elapsed >= BAKE_DURATION:
                state["game_stage"] = "done"

        elif stage == "done":
            screen.blit(baked_images[state["custom_order"]], (660, 150))
            draw_dialog_box(
                screen,
                font,
                f"Your {state['custom_order']} is ready! Click anywhere to play again.",
            )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()









