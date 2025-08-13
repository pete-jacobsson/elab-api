"""
# Lab Protocol Template

This document outlines the hybrid structure for the experiment template, combining a visual table in the main body with structured, auditable checkboxes in the extra fields.

This is deployed as follows:
1. Set up the ro-crate-metadata.json within a dedicated folder
2. Zip
3. Manually load into elabFTW via the UI.



---

## 1. Main Experiment Body (`text`)

This area will contain the fully rendered HTML tables for at-a-glance visual reference. Operators can type directly into these tables and use the main editor's timestamp button.

The body should involve a flag that the record is at-a-glance only and that core record is through the checkboxes.

### Experiment notes
* Free-hand entry

### AVS Runtime & Conditions Table
* A rendered HTML table containing columns for Start/End times and Comments for all AVS steps (N₂ Flow, HCl Injection, Heating, Cooling).

### CRS Runtime & Conditions Table
* A rendered HTML table for all CRS steps (N₂ Flow, HCl Injection, Heating).

### General comments
* Free-hand entry

---

## 2. Extra Fields (`variableMeasured`)

This area contains the structured data inputs. Ticking a checkbox creates a permanent, timestamped entry in the experiment's log.

### Sample Information
---
#### **Sample Names**
* Sample 1 Name (text)
* Sample 2 Name (text)
* Sample 3 Name (text)
* Sample 4 Name (text)

#### **Sample Weights [g]**
* Sample 1 Weight (number)
* Sample 2 Weight (number)
* Sample 3 Weight (number)
* Sample 4 Weight (number)

#### **SnCl₂ Weights [g]**
* Sample 1 SnCl₂ Weight (number)
* Sample 2 SnCl₂ Weight (number)
* Sample 3 SnCl₂ Weight (number)
* Sample 4 SnCl₂ Weight (number)

### AVS Protocol
---
#### **AVS Runtimes (Audit Trail)**
* AVS Extraction Temperature (number - degrees C)
* AVS Extraction Humidity (number - percentage)
* N₂ Flow Started ("type": "datetime-local", "value": ""})
* N₂ Flow Ended ("type": "datetime-local", "value": ""})
* N₂ Flow Comments (text)
* HCl Injection Started ("type": "datetime-local", "value": ""})
* HCl Injection Ended ("type": "datetime-local", "value": ""})
* HCl Injection Comments (text)
* Heating Started ("type": "datetime-local", "value": ""})
* Heating Ended ("type": "datetime-local", "value": ""})
* Heating Comments (text)
* Cooling Started ("type": "datetime-local", "value": ""})
* Cooling Ended ("type": "datetime-local", "value": ""})
* Cooling Comments (text)

#### **AVS Extraction: Empty Filter [g]**
* Sample 1 AVS Empty Filter (number)
* Sample 2 AVS Empty Filter (number)
* Sample 3 AVS Empty Filter (number)
* Sample 4 AVS Empty Filter (number)

#### **AVS Extraction: Filter + Sample [g]**
* Sample 1 AVS Filter + Sample (number)
* Sample 2 AVS Filter + Sample (number)
* Sample 3 AVS Filter + Sample (number)
* Sample 4 AVS Filter + Sample (number)

#### **AVS Extraction Comments**
* General Comments (textarea)
* BaSO₄ Comments (textarea)

### CRS Protocol
---
#### **CRS Runtimes (Audit Trail)**
* CRS Extraction Temperature (number - degrees C)
* CRS Extraction Humidity (number - percentage)
* N₂ Flow Started ("type": "datetime-local", "value": ""})
* N₂ Flow Ended ("type": "datetime-local", "value": ""})
* N₂ Flow Comments (text)
* HCl Injection Started ("type": "datetime-local", "value": ""})
* HCl Injection Ended ("type": "datetime-local", "value": ""})
* HCl Injection Comments (text)
* Heating Started ("type": "datetime-local", "value": ""})
* Heating Ended ("type": "datetime-local", "value": ""})
* Heating Comments (text)

#### **CRS Extraction: Empty Filter [g]**
* Sample 1 CRS Empty Filter (number)
* Sample 2 CRS Empty Filter (number)
* Sample 3 CRS Empty Filter (number)
* Sample 4 CRS Empty Filter (number)

#### **CRS Extraction: Filter + Sample [g]**
* Sample 1 CRS Filter + Sample (number)
* Sample 2 CRS Filter + Sample (number)
* Sample 3 CRS Filter + Sample (number)
* Sample 4 CRS Filter + Sample (number)

#### **CRS Extraction Comments**
* General Comments (textarea)

### Sulphate Protocol
---
#### **Sulphate Extraction: Empty Filter [g]**
* Sample 1 Sulphate Empty Filter (number)
* Sample 2 Sulphate Empty Filter (number)
* Sample 3 Sulphate Empty Filter (number)
* Sample 4 Sulphate Empty Filter (number)

#### **Sulphate Extraction: Filter + Sample [g]**
* Sample 1 Sulphate Filter + Sample (number)
* Sample 2 Sulphate Filter + Sample (number)
* Sample 3 Sulphate Filter + Sample (number)
* Sample 4 Sulphate Filter + Sample (number)

#### **Sulphate Extraction Comments**
* General Comments (textarea)
"""