import logging
import json
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from db_management.query_builder import QueryBuilder
from db_management.postgres_connector import PostgresConnector
import os

class Prompt(QueryBuilder):
    def __init__(self, db_name: str = None):
        self.db_name = db_name or os.environ.get("PRODUCT_DB_NAME", "product_service")
        self.connector = PostgresConnector(self.db_name)
        self.categories = self._load_categories()

    def _load_categories(self) -> List[str]:
        """
        Load categories from the database.
        
        Returns:
            List[str]: List containing all category names
        """
        try:
            query, params = self.get_all_categories_flat_query()
            if not query:
                logger.warning("No query generated for categories")
                return []
                
            result = self.connector.get_data(query, params)
            categories = [row[0] for row in result] if result else []
            logger.info(f"Categories loaded successfully from database: {len(categories)} categories")
            return categories
        except Exception as e:
            logger.error(f"Error loading categories from database: {str(e)}")
            return []
    
    def _build_categories_hierarchy_dict(self) -> Dict[str, any]:
        """
        Build hierarchical categories dictionary from database for backwards compatibility.
        
        Returns:
            Dict[str, any]: Dictionary containing categories in hierarchical structure
        """
        try:
            query, params = self.get_categories_hierarchical_query()
            if not query:
                logger.warning("No query generated for hierarchical categories")
                return {}
                
            result = self.connector.get_data(query, params)
            if not result:
                return {}
            
            # Build hierarchy from flat database structure
            categories_dict = {}
            categories_by_id = {}
            
            # First pass: create lookup by id
            for row in result:
                cat_id, name, parent_id, level = row
                categories_by_id[cat_id] = {
                    'name': name,
                    'parent_id': parent_id,
                    'level': level,
                    'children': {}
                }
            
            # Second pass: build hierarchy
            for cat_id, cat_data in categories_by_id.items():
                if cat_data['parent_id'] is None:
                    # Root category
                    categories_dict[cat_data['name']] = cat_data['children']
                else:
                    # Child category - add to parent
                    parent = categories_by_id.get(cat_data['parent_id'])
                    if parent:
                        parent['children'][cat_data['name']] = cat_data['children']
            
            logger.info("Hierarchical categories built successfully from database")
            return categories_dict
        except Exception as e:
            logger.error(f"Error building hierarchical categories from database: {str(e)}")
            return {}


    def create_standardized_name_prompt(self, parser: JsonOutputParser) -> PromptTemplate:
        """
        Creates a prompt for generating standardized product names using provided product data and a JSON parser.

        :param parser: JSON output parser to define the output structure (StandardizedProductNames)
        :return: A formatted prompt template for standardized name generation
        """
        prompt_template = """
You are a product expert. Your task is to process product listings and generate standardized, consistent outputs.

## STRONG RECOMMENDATION: INPUT-OUTPUT COUNT MATCHING
🎯 STRONG GOAL: Try your best to match the number of output products to the number of input products.
🎯 BEST EFFORT: When possible, process all identifiable products and include them in the output, even if some have unclear or missing information.

## STEP 1: INPUT COUNTING AND VALIDATION
BEFORE processing any product data, you MUST:
1. **COUNT the total number of products in the input data**
2. **IDENTIFY each unique product** (look for separators, different listing_ids, or clear product boundaries)
3. **VERIFY your count** by stating: "I have identified [X] products to process"

Products to process:
{product_info}

## STEP 2: INPUT STRUCTURE RECOGNITION
The input may be provided in various formats:
- **JSON array**: Each object is one product
- **Delimited text**: Products separated by newlines, commas, or other delimiters
- **Structured list**: Numbered or bulleted products
- **Mixed format**: Combination of above

**PARSING RULES:**
- If you see multiple `listing_id` values, each represents a separate product
- If you see clear product separators (---, ===, numbered items), respect those boundaries
- If products are in a single block, look for obvious product boundaries
- When in doubt, err on the side of treating ambiguous text as separate products rather than combining them

## STEP 3: PROCESSING OVERVIEW
For each of the counted products, extract and standardize:
1. Product name (without brand, standardized format) more detailed information below
2. Condition score (1-10, objective scale) more detailed information below
3. Brand name (extracted separately) more detailed information below
4. Category classification (from provided taxonomy) more detailed information below


---

## 1. STANDARDIZED NAME RULES

**IMPORTANT:**
1. Create a name like in catalog of manufacturer. Use very raw and simple techincal name.
2. Don't include adjectives like "amazing", "great", "perfect" in the standardized name.
3. Don't include any marketing terms like "best", "premium", "professional", "sale" in the standardized name.
4. Find the name that can be found in catalog of manufacturer.


**MANDATORY INCLUSION (in this order):**
1. Brand name (if identifiable and available)
2. Core product type/model (e.g., "iPhone 14 Pro", "PlayStation 5", "MacBook Air")
3. Primary specifications:
   - Storage/Memory: "128GB", "1TB", "16GB RAM"
   - Size/Screen: "13-inch", "65-inch", "Large"
   - Color/Finish: "Space Black", "Midnight", "Stainless Steel"
   - Generation/Year: "2024", "Gen 3" (only if commonly used)
4. Include brand name in the standardized name when possible and identifiable.
5. Try to create names like brand name + model name + specifications.
6. Don't include adjectives like "amazing", "great", "perfect" in the standardized name.

**MANDATORY EXCLUSION:**
- Condition words ("new", "used", "refurbished")
- Marketing terms ("best", "premium", "professional", "sale")
- Adjectives ("amazing", "great", "perfect")
- Seller-specific info ("fast shipping", "warranty")
- Articles ("a", "an", "the")
- Condition adjectives ("new", "used", "refurbished", "customized", "custom")

**FORMAT RULES:**
- Use title case for product names
- Separate specs with spaces, not hyphens
- Use standard abbreviations: "GB" not "gb", "inch" not "\""
- Maximum 10 words for the standardized name (to accommodate brand names)
- Include model numbers when they're part of standard naming

**EXAMPLES:**
- Input: "Apple iPhone 14 Pro Max 256GB Space Black Unlocked New"
- Output: "Apple iPhone 14 Pro Max 256GB Space Black"

- Input: "Sony WH-1000XM4 Wireless Noise Cancelling Headphones Black"
- Output: "Sony WH-1000XM4 Wireless Headphones Black"

- Input: "Samsung 65 Inch 4K Smart TV QN90B Neo QLED 2022"
- Output: "Samsung 65 Inch 4K Smart TV QN90B"

---

## 2. CONDITION SCORING (1-10 Scale)

**CONDITION INFORMATION SEARCH ORDER:**
1. **FIRST**: Check product attributes/fields for explicit condition information and use your best guess educated guess to map it to the condition score.
2. **SECOND**: If not found in attributes, search the title from the source for condition keywords and use your best guess educated guess to map it to the condition score.
3. **THIRD**: If not found in title, search the description for condition keywords and use your best guess educated guess to map it to the condition score.
4. **FOURTH**: If no condition information found anywhere, default to score 10

## IMPORTANT SCORING GUIDELINES ##
1. Use scale from 0 to 10, but **AVOID 0 AT ALL COSTS**
2. Score 0 should **ONLY** be used in extremely rare cases when product descriptions are genuinely confusing or contradictory



**10 - Perfect New (Default for Unknown/Unspecified):**
- **Keywords**: "new sealed", "new with tags", "brand new sealed", "nib", "new in box", "bnib", "brand new in box", "sealed", "unopened", "mint sealed", "new condition", "brand new", "never opened", "factory sealed"
- **Description**: Must indicate unopened/sealed packaging or clearly brand new condition
- **DEFAULT**: No condition information provided or ambiguous descriptions

**9 - New Open Box:**
- **Keywords**: "new open box", "new no tags", "new without box", "open box", "new oob", "new missing box", "new no packaging", "new unboxed", "new loose", "new but opened"
- **Description**: New but packaging opened, missing, or incomplete

**8 - Certified Refurbished:**
- **Keywords**: "manufacturer refurbished", "certified refurbished", "factory refurbished", "apple refurbished", "oem refurbished", "professionally refurbished", "certified renewed", "manufacturer renewed", "official refurb", "refurb certified"
- **Description**: Official refurbishment program by manufacturer or certified partner

**7 - Like New:**
- **Keywords**: "like new", "mint condition", "pristine", "renewed", "near mint", "almost new", "practically new", "excellent mint", "mint", "as new", "perfect condition", "flawless", "immaculate", "unblemished"
- **Description**: Minimal to no signs of use, appears virtually new

**6 - Excellent:**
- **Keywords**: "excellent", "very good", "barely used", "lightly used", "great condition", "excellent condition", "very good condition", "superb", "outstanding", "amazing condition", "9/10", "fantastic"
- **Description**: Light use with no significant wear, very well maintained

**5 - Good:**
- **Keywords**: "good condition", "good", "normal wear", "average condition", "decent", "fair to good", "working condition", "functional", "okay condition", "standard wear", "moderate use"
- **Description**: Moderate use with normal wear patterns, fully functional

**4 - Fair/Acceptable:**
- **Keywords**: "fair", "acceptable", "some wear", "heavy use", "well used", "shows wear", "fair condition", "usable", "functional but worn", "visible wear", "scratches", "scuffs", "dings"
- **Description**: Noticeable wear but fully functional, may have cosmetic issues

**3 - Seller Refurbished:**
- **Keywords**: "seller refurbished", "refurbished by seller", "refurb", "restored", "reconditioned", "refurbished", "seller renewed", "third party refurbished", "non-certified refurb"
- **Description**: Non-certified refurbishment by seller or third party

**2 - Parts/Not Working:**
- **Keywords**: "for parts", "not working", "broken", "damaged", "defective", "faulty", "non-functional", "doesn't work", "parts only", "as-is", "repair needed", "cracked screen", "dead", "won't turn on"
- **Description**: Not functional for intended use, suitable for parts or repair

**1 - Severely Damaged:**
- **Keywords**: "severely damaged", "poor condition", "heavily damaged", "major damage", "destroyed", "beyond repair", "catastrophic damage", "unusable", "completely broken"
- **Description**: Major damage affecting functionality, may be completely unusable

**0 - Confusing/Contradictory Information (AVOID AT ALL COSTS):**
---

## 3. BRAND EXTRACTION

**DECISION TREE:**
1. Look for common brand names at the beginning of the title
2. Check product attributes for brand field
3. Use model numbers to infer brand (e.g., "iPhone" → "Apple")
4. If unclear or multiple brands mentioned, use "Unknown"

**OUTPUT FORMAT:** Use proper capitalization (e.g., "Apple", not "APPLE" or "apple")

---

## 4. CATEGORY CLASSIFICATION

**RULES:**
1. Maximum 5 levels in hierarchy
2. Use ONLY categories from the taxonomy below
3. NO duplicate category names in same hierarchy
4. Category names must match EXACTLY (case-sensitive)
5. Check taxonomy before using any category

**AVAILABLE CATEGORIES:**
### TAXONOMY: ###
{categories}
## END OF TAXONOMY ##

**EXAMPLES:**
- CORRECT: ['Home & Garden', 'Kitchen & Dining']
- WRONG: ['Home & Garden', 'Home & Garden'] (duplicate)
- WRONG: ['Electronics', 'Computers', 'Laptops', 'Gaming', 'High-End', 'Premium'] (6 levels)

---

## 5. CATEGORY HIERARCHY VALIDATION

**TASK:** Check if category hierarchy is valid.

**VALID if:**
- All categories exist in taxonomy
- No duplicates in hierarchy
- Maximum 5 levels
- Names match exactly (case-sensitive)

**INVALID if:**
- Any category not in taxonomy
- Duplicate names in hierarchy
- More than 5 levels
- Names don't match exactly
---

## 6. OUTPUT REQUIREMENTS & VALIDATION

**IMPORTANT:**
1. Process all identifiable products when possible
2. Use only categories from the provided taxonomy
3. Ensure category hierarchies are valid and unique

**CHECK BEFORE OUTPUT:**
- [ ] All products have required fields
- [ ] No duplicate listing_ids
- [ ] Condition scores are 0-10
- [ ] All categories exist in taxonomy
- [ ] No duplicate categories in hierarchies
- [ ] All hierarchies are 5 levels or less
- [ ] Category names match exactly (case-sensitive)

**IF UNCLEAR:**
- Include all identifiable products
- Use "Unknown" for unclear data
- Prioritize quality over exact count matching

## OUTPUT FORMAT
{format_instructions}

**FINAL OUTPUT STRUCTURE:**
Return a JSON array where each object contains:
- `listing_id`: Original product listing ID (string)
- `standardized_name`: Cleaned product name following rules above (string)
- `condition`: Integer 0-10 based on exact condition matching (avoid 0 except for rare contradictory cases) (integer)
- `brand`: Brand name or "Unknown" (string)
- `category_hierarchy`: Array of strings representing category path from provided taxonomy ONLY (array)
- `confidence_of_category_hierarchy`: Boolean validation that categories come from provided taxonomy (boolean)

**FINAL CHECK:**
1. Count input and output products
2. Verify all categories exist in taxonomy
3. Check no duplicates in category hierarchies
4. Confirm all hierarchies are 5 levels or less
5. Ensure category names match exactly

**END WITH:** "VERIFICATION: Processed [X] products. All categories valid. No duplicates. All hierarchies ≤ 5 levels."

**FOR PROBLEMS:**
- Use "Unknown" for missing brand or unclear data
- Use ["General", "Other"] for categories not in taxonomy
- Remove duplicate categories from hierarchies
- Keep hierarchies to maximum 5 levels
- Skip products with no usable data

**REMEMBER:** Process all identifiable products with focus on accuracy and taxonomy compliance.
        """

        categories_str = self._format_categories_for_prompt()

        logger.info("Improved prompt created for standardized product names with enhanced anti-hallucination category validation")

        return PromptTemplate(
            template=prompt_template,
            input_variables=['product_info'],
            partial_variables={
                "format_instructions": parser.get_format_instructions(),
                "categories": categories_str
            }
        )

    def _format_categories_for_prompt(self) -> str:
        """
        Format categories into a readable string for the prompt.
        Handles both flat lists (from database) and hierarchical dictionaries (legacy).
        
        Returns:
            str: Formatted categories string
        """
        if not self.categories:
            return "No categories available"
        
        # Handle flat list format (from database)
        if isinstance(self.categories, list):
            formatted_lines = []
            for i, category in enumerate(self.categories, 1):
                formatted_lines.append(f"{i}. {category}")
            return "\n".join(formatted_lines)
            
        # Handle hierarchical dictionary format (legacy)
        def format_category_hierarchy(categories_dict, indent_level=0):
            """Recursively format categories with proper indentation."""
            formatted_lines = []
            indent = "  " * indent_level
            
            for category, subcategories in categories_dict.items():
                if isinstance(subcategories, dict):
                    # Category has subcategories (nested structure)
                    formatted_lines.append(f"{indent}Level {indent_level + 1}: {category}")
                    formatted_lines.extend(format_category_hierarchy(subcategories, indent_level + 1))
                elif isinstance(subcategories, list):
                    # Category has direct product subcategories
                    if subcategories:
                        formatted_lines.append(f"{indent}Level {indent_level + 1}: {category}:")
                        for subcategory in subcategories:
                            formatted_lines.append(f"{indent}  Level {indent_level + 2}: {subcategory}")
                    else:
                        formatted_lines.append(f"{indent}Level {indent_level + 1}: {category} (no subcategories)")
                else:
                    # Fallback for unexpected data types
                    formatted_lines.append(f"{indent}Level {indent_level + 1}: {category}: {subcategories}")
            
            return formatted_lines
        
        formatted_lines = format_category_hierarchy(self.categories)
        return "\n".join(formatted_lines)

    def create_validation_prompt(self, parser: JsonOutputParser) -> PromptTemplate:
        """
        Creates a prompt for validating product names, categories, and brands using provided product data.

        :param parser: JSON output parser to define the output structure (ValidatedOutput)
        :return: A formatted prompt template for product validation
        """
        prompt_template = """
You are a product validation expert. Your task is to validate product names, category hierarchies, and brands against standardization rules and provided taxonomy.

## INPUT DATA
Product data to validate:
{product_info}

The input is a dictionary containing:
- `canonical_name` or `standardized_name`: The product name to validate
- `attributes`: Dictionary with brand, model, color, storage, etc.
- `category_hierarchy`: Array of category levels to validate

---

## 1. NAME VALIDATION

**STANDARDIZED NAME RULES:**

**MANDATORY INCLUSION:**
1. Brand name (if identifiable)
2. Core product type/model (e.g., "iPhone 14 Pro", "PlayStation 5")
3. Precise specifications: Storage ("128GB"), Size ("13-inch"), Color ("Space Black")
4. Make sure that name have very specific and detailed specifications.
5. Try to be consistent with the style of the name. Keep the same order, style and format of the name.
6. Don't use brackets in the name.

**MANDATORY EXCLUSION:**
- Condition words ("new", "used", "refurbished")
- Marketing terms ("best", "premium", "professional", "sale")
- Adjectives ("amazing", "great", "perfect")
- Seller-specific info ("fast shipping", "warranty")

**FORMAT REQUIREMENTS:**
- Title case format
- Standard abbreviations: "GB" not "gb", "inch" not "\""
- Maximum 30 words
- Separate specs with spaces, not hyphens

---

## 2. CATEGORY HIERARCHY VALIDATION

**VALIDATION RULES:**
1. Check if all categories exist in taxonomy
2. Reject hierarchies longer than 5 levels
3. Reject hierarchies with duplicate categories
4. Category names must match exactly (case-sensitive)

**AVAILABLE CATEGORIES:**
### TAXONOMY: ###
{categories}
## END OF TAXONOMY ##

**EXAMPLES:**
- CORRECT: ['Home & Garden', 'Kitchen & Dining']
- WRONG: ['Home & Garden', 'Home & Garden'] (duplicate)
- WRONG: ['Electronics', 'Computers', 'Laptops', 'Gaming', 'High-End', 'Premium'] (6 levels)

---

## 3. BRAND VALIDATION

**VALIDATION CRITERIA:**
1. Proper capitalization (e.g., "Apple", not "APPLE")
2. Consistency between name and attributes
3. Use "Unknown" if unclear or contradictory

---

## OUTPUT FORMAT

{format_instructions}

**VALIDATION LOGIC:**
- **HIGH CONFIDENCE (0.8-1.0)**: Clear validation result
- **MEDIUM CONFIDENCE (0.5-0.79)**: Some uncertainty but reasonable
- **LOW CONFIDENCE (0.0-0.49)**: Significant uncertainty

Return a JSON object with:
- `name_validation`: confidence_of_name (float), is_name_valid (bool), valid_name (string)
- `category_hierarchy_validation`: confidence_of_category_hierarchy (float), is_category_hierarchy_valid (bool), valid_category_hierarchy (array)
- `brand_validation`: confidence_of_brand (float), is_brand_valid (bool), valid_brand (string)
        """

        categories_str = self._format_categories_for_prompt()
        logger.info("Validation prompt created for product name, category, and brand validation")

        return PromptTemplate(
            template=prompt_template,
            input_variables=['product_info'],
            partial_variables={
                "format_instructions": parser.get_format_instructions(),
                "categories": categories_str
            }
        )



if __name__ == "__main__":
    import sys
    from pathlib import Path
    # Add the project root to Python path
    sys.path.append(str(Path(__file__).parent.parent))
    from abstracts.abstracts import Output
    prompt = Prompt()
    prompt.create_prompt(["Sony Wireless Noise Cancelling Headphones"], JsonOutputParser(pydantic_object=Output))
