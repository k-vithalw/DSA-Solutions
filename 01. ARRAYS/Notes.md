# Arrays — Quick Revision Notes

> **DEMO ONLY:** This is a verified summary of a standard approach, not a record of the user's implementation or prior solved work.

### LeetCode #1 — Two Sum ![EASY](https://img.shields.io/badge/-EASY-1A7F37?style=flat-square)

**Pattern:** HashMap complement lookup.

**Key Insight:** For each value, the needed partner is `target - current`. A map can check whether that partner has already appeared.

**Approach:** Scan the array once. Look up the current value's complement before storing the current value and index. If found, return the stored and current indices; otherwise, add the current value-index pair to the map.

**Pattern Visualization:**

```mermaid
flowchart TD
    A("For each index i") --> B("needed = target - nums[i]")
    B --> C("needed in seen map?")
    C -- Yes --> D("Return [seen[needed], i]")
    C -- No --> E("Store nums[i] -> i")
    E --> F("Continue to next index")
    F --> A

    classDef action fill:#1e3a8a,stroke:#cbd5e1,color:#ffffff,stroke-width:2px
    classDef decision fill:#78350f,stroke:#cbd5e1,color:#ffffff,stroke-width:2px
    classDef success fill:#14532d,stroke:#cbd5e1,color:#ffffff,stroke-width:2px
    classDef continuation fill:#334155,stroke:#cbd5e1,color:#ffffff,stroke-width:2px
    class A,B,E action
    class C decision
    class D success
    class F continuation
    linkStyle 0,1,4,5 stroke:#64748b,stroke-width:2px
    linkStyle 2 stroke:#15803d,stroke-width:3px
    linkStyle 3 stroke:#c2410c,stroke-width:3px
```

**Formula Block:**

> `complement = target - nums[i]`

| **Purpose** | **Application** |
| --- | --- |
| Find the value needed to reach the target | Look up the complement in the map before storing `nums[i]` |

**Complexity:**

| ![TIME COMPLEXITY: O(n) average](https://img.shields.io/badge/TIME%20COMPLEXITY-O%28n%29%20average-0969DA?style=flat-square) | ![SPACE COMPLEXITY: O(n)](https://img.shields.io/badge/SPACE%20COMPLEXITY-O%28n%29-6639BA?style=flat-square) |
| :---: | :---: |

**Java:** Not verified in current checkout.

**Remember:** Check the map before inserting the current value so an element is not paired with itself; duplicate values at different indices can still form the pair.
