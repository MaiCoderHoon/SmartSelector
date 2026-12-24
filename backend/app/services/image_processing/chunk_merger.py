import json
from collections import Counter
from typing import List, Dict, Any

def _subject_key(subject: Dict[str, Any]) -> str:
    # Colour is left out so that two readings of one cell never count twice.
    return json.dumps({k: v for k, v in subject.items() if k != "color"}, sort_keys=True)

class ChunkMerger:
    @staticmethod
    def merge(parsed_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Merges parsed JSON results from multiple chunks into one unified structure.
        - Merges sections with the same name.
        - Merges subjects within sections.
        - Removes duplicates.
        - Preserves ordering.
        """
        merged_sections_map = {}
        ordered_section_names = []

        for chunk in parsed_chunks:
            sections = chunk.get("sections", [])
            for section_data in sections:
                section_name = section_data.get("section")
                if not section_name:
                    continue
                
                # If section not seen before, initialize it
                if section_name not in merged_sections_map:
                    merged_sections_map[section_name] = {
                        "section": section_name,
                        "subjects": []
                    }
                    ordered_section_names.append(section_name)
                
                # Merge subjects. Chunks overlap, so a row can be read more than
                # once, but a teacher can also appear several times in one row.
                # Keep as many copies as the fullest single chunk reported.
                existing_subjects = merged_sections_map[section_name]["subjects"]
                already_merged = Counter(_subject_key(s) for s in existing_subjects)
                in_this_chunk = Counter()

                for subject in section_data.get("subjects", []):
                    key = _subject_key(subject)
                    in_this_chunk[key] += 1
                    if in_this_chunk[key] > already_merged[key]:
                        existing_subjects.append(subject)

        # Reconstruct the final list of sections preserving original order
        final_sections = [merged_sections_map[name] for name in ordered_section_names]
        
        return {"sections": final_sections}
