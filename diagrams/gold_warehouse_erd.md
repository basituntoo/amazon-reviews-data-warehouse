```mermaid

erDiagram

&nbsp;   DIM\_PRODUCT ||--o{ FACT\_REVIEWS : has

&nbsp;   DIM\_DATE ||--o{ FACT\_REVIEWS : dates

&nbsp;   DIM\_PRODUCT ||--o{ BRIDGE\_PRODUCT\_CATEGORY : belongs\_to

&nbsp;   DIM\_CATEGORY ||--o{ BRIDGE\_PRODUCT\_CATEGORY : contains



&nbsp;   DIM\_PRODUCT {

&nbsp;       bigint product\_key PK

&nbsp;       text asin UK

&nbsp;       text product\_title

&nbsp;       text brand

&nbsp;       numeric price

&nbsp;   }



&nbsp;   DIM\_CATEGORY {

&nbsp;       bigint category\_key PK

&nbsp;       text category\_path UK

&nbsp;       text category\_level\_1

&nbsp;       text category\_level\_2

&nbsp;       text category\_level\_3

&nbsp;       text category\_level\_4

&nbsp;       text category\_level\_5

&nbsp;       text category\_level\_6

&nbsp;       text category\_level\_7

&nbsp;   }



&nbsp;   DIM\_DATE {

&nbsp;       integer date\_key PK

&nbsp;       date full\_date UK

&nbsp;       integer day\_of\_month

&nbsp;       integer month\_number

&nbsp;       text month\_name

&nbsp;       integer quarter\_number

&nbsp;       integer year\_number

&nbsp;       text day\_of\_week

&nbsp;   }



&nbsp;   BRIDGE\_PRODUCT\_CATEGORY {

&nbsp;       bigint product\_key PK, FK

&nbsp;       bigint category\_key PK, FK

&nbsp;   }



&nbsp;   FACT\_REVIEWS {

&nbsp;       bigint review\_key PK

&nbsp;       bigint source\_review\_id UK

&nbsp;       bigint product\_key FK

&nbsp;       integer date\_key FK

&nbsp;       text reviewer\_id

&nbsp;       numeric rating

&nbsp;       integer helpful\_votes

&nbsp;       integer total\_votes

&nbsp;       text review\_text

&nbsp;       text summary

&nbsp;   }

```

