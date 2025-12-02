from deta import Deta
from pprint import pprint
import streamlit as st
import json
import os
from typing import List


# --- Deta initialization ---
deta = None
sl = None
recipes = None

try:
    DETA_KEY = st.secrets.get("DATA_KEY")
    if not DETA_KEY:
        st.error("Deta Key not found in secrets.toml. Please provide DATA_KEY in .streamlit/secrets.toml")
    else:
        deta = Deta(DETA_KEY)
        sl = deta.Base("sl")
        recipes = deta.Base("recipes")
except Exception as e:
    print("Failed to initialize Deta:")
    pprint(e)
    st.error("Failed to initialize Deta: Please check your DATA_KEY and internet connection. See logs for details.")
    deta = None


#---SHOPPING LIST FUNCTIONS---#


def enter_shopping_list_items(weeknumber: str, title: str, shopping_list: dict):
    """Add a shopping list keyed by the string weeknumber.

    Returns the Deta response on success, or None on failure.
    """
    if not deta:
        return None
    try:
        return sl.put({"key":str(weeknumber), "title":title, "shopping_list":shopping_list})
    except Exception as e:
        pprint(e)
        st.error(f"Error saving shopping list for week {weeknumber}: Operation failed. Check logs for details.")
        return None


def get_shopping_list(weeknumber: str):
    """Returns the entire shopping list item for a certain week based on string `weeknumber`.

    Returns the Deta record or None.
    """
    if not deta:
        return None
    try:
        return sl.get(str(weeknumber))
    except Exception as e:
        st.warning(f"Could not retrieve shopping list for week {weeknumber}. It might not exist.")
        return None


def update_shopping_list(weeknumber: str, update_dict: dict):
    """Updates shopping list categories by appending lists of items to the target week's categories.

    `update_dict` should be a mapping of category => list_of_items.
    """
    if not deta:
        return None
    try:
        # Build a single Deta update payload, using sl.util.append for each category
        shopping_list_update_line = {}
        for key, value in update_dict.items():
            if not isinstance(value, list):
                value = [value]
            shopping_list_update_line[f"shopping_list.{key}.items"] = sl.util.append(value)
        # Perform a single update call
        sl.update(shopping_list_update_line, str(weeknumber))
        return True
    except Exception as e:
        pprint(e)
        st.error(f"Error updating shopping list for week {weeknumber}: Operation failed. Check logs for details.")
        return None


def remove_item_shopping_list(weeknumber: str, item_cat: str, item_to_remove: str):
    """Remove one occurrence of item_to_remove from the specified category in the week's shopping list.
    Uses a safe fetch-update pattern so the list is replaced instead of trying to use Deta remove ops.
    """
    if not deta:
        return None
    try:
        shopping_list_data = get_shopping_list(weeknumber)
        if not shopping_list_data:
            st.warning("Cannot remove item: Shopping list not found.")
            return

        shopping_list_to_change = shopping_list_data["shopping_list"].get(item_cat, {}).get('items', [])
        # Remove only the first occurrence
        if item_to_remove in shopping_list_to_change:
            shopping_list_to_change.remove(item_to_remove)
            shopping_list_update_line = {f"shopping_list.{item_cat}.items": shopping_list_to_change}
            sl.update(shopping_list_update_line, str(weeknumber))
        else:
            st.warning(f"Item '{item_to_remove}' not found in category '{item_cat}'.")
    except Exception as e:
        pprint(e)
        st.error("Error removing item from shopping list: Operation failed. Check logs for details.")
        return None


#---RECIPE FUNCTIONS


def get_recipes():
    """Return all recipes from the database. Returns an empty list if error occurs or no recipes found."""
    if not deta:
        # No Deta instance available, try to return cached recipes (if any)
        try:
            cache_file = os.path.join('.', '.cache', 'recipes_cache.json')
            if os.path.exists(cache_file):
                with open(cache_file, 'r', encoding='utf-8') as fh:
                    cached = json.load(fh)
                st.info("Using cached recipes (offline mode)")
                return cached
        except Exception:
            pass
        return []
    try:
        fetched = recipes.fetch().items
        # store cache for offline availability
        try:
            cache_dir = os.path.join('.', '.cache')
            os.makedirs(cache_dir, exist_ok=True)
            cache_file = os.path.join(cache_dir, 'recipes_cache.json')
            with open(cache_file, 'w', encoding='utf-8') as fh:
                json.dump(fetched, fh, ensure_ascii=False, indent=2)
        except Exception as _:
            # Ignore cache write errors, but print for diagnostics
            print("Warning: Could not write recipes cache.")
        return fetched
    except Exception as e:
        # Save the error server-side and show a simple user message
        pprint(e)
        # Attempt to use cached recipes if available
        try:
            cache_file = os.path.join('.', '.cache', 'recipes_cache.json')
            if os.path.exists(cache_file):
                with open(cache_file, 'r', encoding='utf-8') as fh:
                    cached = json.load(fh)
                st.info("Using cached recipes (offline mode)")
                return cached
        except Exception:
            # ignore cache read errors
            pass

        st.warning("Unable to fetch recipes from the server. Check internet connectivity and DETA key.")
        return []


def enter_recipe(name: str, ingredients: list, instructions: list, active: bool = False):
    """Using the Deta put method with the recipe name as the key, this function inserts the ingredients and instructions into the database.
    The default False value for the active parameter will be used to determine if the recipe is in this week’s column or not."""
    if not deta:
        return None
    try:
        return recipes.put({"key": name, "ingredients": ingredients, "instructions": instructions, "active": active})
    except Exception as e:
        pprint(e)
        st.error(f"Error saving recipe '{name}': Operation failed. Check logs for details.")
        return None


def get_recipe_status(col_nr: str = "a"):
    """A function to easily get the status of a recipe and append it to the correct list used in the shopping_list.py file. The col_nr parameter is used to determine the column a recipe is placed into."""
    needed_recipe_list = []
    if col_nr == "a":
        for recipe in get_recipes():
            if recipe["active"] == True:
                needed_recipe_list.append(recipe)
    elif col_nr =="b":
        for recipe in get_recipes():
            if recipe["active"] == False:
                needed_recipe_list.append(recipe)
    return needed_recipe_list


def update_recipe_status(key: str):
    """This function will change the boolean active variable and just inverts the current boolean status."""
    if not deta:
        return None
    try:
        to_change = recipes.get(key)
        if not to_change:
            st.warning(f"Recipe '{key}' not found.")
            return None
        changed = {"active": not bool(to_change.get("active", False))}
        recipes.update(changed, key)
        return True
    except Exception as e:
        pprint(e)
        st.error(f"Error updating recipe status for '{key}': Operation failed. Check logs for details.")
        return None


def add_ingredients_to_shopping_list(key: str, weeknumber: str, target_category: str = "snacks"):
    """Retrieve recipe ingredients and append them to the selected category for the week's shopping list.

    Ingredients are cleaned (leading dashes and whitespace removed). The function uses a single Deta update append operation
    instead of looping individual updates.
    """
    if not deta:
        return None
    try:
        ingredients_rec = recipes.get(key)
        if not ingredients_rec:
            st.warning(f"Recipe '{key}' not found.")
            return None

        # Strip leading '-' and whitespace and filter empty strings
        cleaned_ingredients = [ing.lstrip('-').strip() for ing in ingredients_rec.get("ingredients", []) if ing and ing.strip()]
        if not cleaned_ingredients:
            st.info(f"No ingredients to add for recipe '{key}'.")
            return None

        shopping_list_update_line = {f"shopping_list.{target_category}.items": sl.util.append(cleaned_ingredients)}
        sl.update(shopping_list_update_line, str(weeknumber))
        return True
    except Exception as e:
        pprint(e)
        st.error("Error adding ingredients to shopping list: Operation failed. Check logs for details.")
        return None


def copy_shopping_list(source_week: str, target_week: str):
    """Copy shopping list from source_week to target_week.

    This function merges items from source into target; it only appends items that are not already present.
    """
    if not deta:
        return None
    try:
        src = get_shopping_list(str(source_week))
        if not src:
            st.warning(f"Source week '{source_week}' not found")
            return None
        target = get_shopping_list(str(target_week))
        src_list = src.get("shopping_list", {})

        if not target:
            # Create target with source content
            title = src.get("title", f"Shopping list copied from {source_week}")
            return enter_shopping_list_items(str(target_week), title, src_list)
        else:
            # Merge by category: avoid duplicates
            to_update = {}
            for cat, val in src_list.items():
                src_items = val.get("items", [])
                if not src_items:
                    continue
                tgt_items = target.get("shopping_list", {}).get(cat, {}).get("items", [])
                new_items = [item for item in src_items if item not in tgt_items]
                if new_items:
                    to_update[cat] = new_items
            if to_update:
                return update_shopping_list(str(target_week), to_update)
            return True
    except Exception as e:
        pprint(e)
        st.error("Error copying shopping list: Operation failed. Check logs for details.")
        return None