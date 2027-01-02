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

## Element: FUNCTIONAL_REQUIREMENT

### Field: UID

**Type**: String
**Required**: True

### Field: STATUS

**Type**: String
**Human title**: Status
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

### Field: FIT_CRITERION

**Type**: String
**Human title**: Fit criterion
**Required**: False

### Field: RATIONALE

**Type**: String
**Human title**: Rationale
**Required**: False

### Relations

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

**Role**: Open issue
**Reverse role**: Open issue for

#### Relation: Parent

**Role**: Concerns concept
**Reverse role**: Concerned by

## Element: BUSINESS_RULE

### Field: UID

**Type**: String
**Required**: True

### Field: STATUS

**Type**: String
**Human title**: Status
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

### Relations

#### Relation: File

#### Relation: Parent

**Role**: Decision basis
**Reverse role**: Basis for

#### Relation: Parent

**Role**: Constrains requirement
**Reverse role**: Constrained by


## Element: DOMAIN_DECISION

### Field: UID

**Type**: String
**Required**: True

### Field: STATUS

**Type**: String
**Human title**: Status
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

### Relations

#### Relation: File


## Element: OPEN_QUESTION

### Field: UID

**Type**: String
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

### Relations

#### Relation: File


## Element: SCENARIO

### Field: UID

**Type**: String
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

### Relations

#### Relation: File

#### Relation: Parent

**Role**: Illustrates
**Reverse role**: Illustrated by

#### Relation: Parent

**Role**: Uses observations from
**Reverse role**: Supplies observations for


#### Relation: Parent

**Role**: Open issue
**Reverse role**: Open issue for

## Element: VISION_PRINCIPLE

### Field: UID

**Type**: String
**Required**: True

### Field: STATUS

**Type**: String
**Human title**: Status
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

### Relations

#### Relation: File


## Element: CONTRACT

### Field: UID

**Type**: String
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

### Relations

#### Relation: File

#### Relation: Parent

**Role**: Contract basis
**Reverse role**: Specified by contract

#### Relation: Parent

**Role**: Decision basis
**Reverse role**: Basis for

#### Relation: Parent

**Role**: Governing rule
**Reverse role**: Governs

## Element: DOMAIN_ENTITY

**Composite**: True

### Field: UID

**Type**: String
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True


## Element: ACTOR

### Field: UID

**Type**: String
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True


## Element: DOMAIN_CONCEPT

### Field: UID

**Type**: String
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True


## Element: DOMAIN_RELATION

### Field: UID

**Type**: String
**Required**: True

### Field: STATUS

**Type**: String
**Human title**: Status
**Required**: True

### Field: TITLE

**Type**: String
**Human title**: Title
**Required**: True

### Field: STATEMENT

**Type**: String
**Human title**: Statement
**Required**: True

### Relations

#### Relation: Parent

**Role**: Endpoint
**Reverse role**: Relationship

#### Relation: Parent

**Role**: Mediated by
**Reverse role**: Mediates
