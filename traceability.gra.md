# StrictDoc Markdown Grammar

## Element: SECTION

**Composite**: True

### Field: UID

**Type**: String
**Required**: False

### Field: LEVEL

**Type**: String
**Human title**: Level
**Required**: False

### Field: PREFIX

**Type**: String
**Human title**: Prefix
**Required**: False

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

## Element: TEXT

### Field: UID

**Type**: String
**Required**: False

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

## Element: REQUIREMENT

### Field: UID

**Type**: String
**Required**: False

### Field: LEVEL

**Type**: String
**Human title**: Level
**Required**: False

### Field: STATUS

**Type**: String
**Human title**: Status
**Required**: False

### Field: TAGS

**Type**: String
**Human title**: Tags
**Required**: False

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: False

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: False

### Field: RATIONALE

**Type**: String
**Human title**: Rationale
**Required**: False

### Field: COMMENT

**Type**: String
**Human title**: Comment
**Required**: False

### Relations

#### Relation: Parent

#### Relation: File

#### Relation: Parent

**Role**: Decision basis
**Reverse role**: Basis for

#### Relation: Parent

**Role**: Vision basis
**Reverse role**: Basis for

#### Relation: Parent

**Role**: Governing rule
**Reverse role**: Governs

#### Relation: Parent

**Role**: Constrains requirement
**Reverse role**: Constrained by

#### Relation: Parent

**Role**: Open issue
**Reverse role**: Open issue for

#### Relation: Parent

**Role**: Illustrates
**Reverse role**: Illustrated by

#### Relation: Parent

**Role**: Contract basis
**Reverse role**: Specified by contract

#### Relation: Parent

**Role**: Uses observations from
**Reverse role**: Supplies observations for
