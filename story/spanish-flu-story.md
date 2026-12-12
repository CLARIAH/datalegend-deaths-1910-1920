# The 'Spanish' Flu Epidemic in The Netherlands 1918-19

Original: https://druid.datalegend.net/fair-paper-project/-/stories/The-Spanish-Flu-Epidemic-in-NL

```
<lncsmetadata>
authors:
  - name: Ruben Schalk
    orcid: 0000-0003-1991-5289
    affiliation: 1
  - name: Rick Mourits
    orcid: 0000-0002-2267-1679
    affiliation: 1,2
  - name: Ingrid van Dijk
    orcid: 0000-0001-6549-9090
    affiliation: 2,3
  - name: Auke Rijpma
    orcid: 0000-0002-8950-8227
    affiliation: 1
  - name: Richard Zijdeman
    orcid: 0000-0003-3902-3720
    affiliation: 4
affiliations:
  - id: 1
    name: Utrecht University
  - id: 2
    name: Radboud University
  - id: 3
    name: Lund University
  - id: 4
    name: International Institute of Social History
keywords:
  - Epidemics
  - FAIR Paper
abstract: This datastory uses Dutch death certificates from 1910-20 to map the temporal, spatial and social distribution of the 'Spanish' flu epidemic that hit The Netherlands in 1918-19. Some regions, such as Groningen were notably more affected than others. 
</lncsmetadata>
```

# I. The dataset

Thanks to the indexation efforts of archives and the [LINKS project](https://iisg.amsterdam/en/hsn/projects/links), large parts of the Dutch civil registry ('Burgerlijke Stand') are now becoming available for historians. The death certificates used here are retrieved from [openarch.nl](https://www.openarchieven.nl/) (available [here](https://www.openarchieven.nl/exports/csv/)). From the individual death certificates files per archive, one combined dataset was created. One challenge of working with these certificates is that the same certificate may have been indexed by more than one archive. These were deduplicated using a combination of date of death, location and similar full names (using string distances). Key variables were subsequently cleaned and standardized, such as age at death, place names, and occupations. Using different string match combinations, place names were standardized against the [Historical Dutch Toponyms dataset](https://iisg.amsterdam/en/hsn/data/place-names), to retrieve coordinates and Amsterdam Codes. Occupations were matched against the file [HSN Occupations](https://iisg.amsterdam/en/hsn/data/occupations) to retrieve HISCO, HISCLASS and HISCAM categorizations. All related R scripts can be found at our [Github repository](https://github.com/CLARIAH/wp4-civreg). The dataset was then converted into Linked Data with [COW](https://github.com/CLARIAH/COW), using the "Persons table" datamodel designed by Gerrit Bloothooft and Kees Mandemakers in the LINKS project. The complete Linked Dataset and the related metadata scheme can be explored at [Druid](https://druid.datalegend.net/dataLegend/deaths-1910-1920/).

The table below demonstrates the success of the standardization efforts, presented as Linked Data.

## Share of death certificates with standardized places of death and occupations:

***Share of death certificates with standardized places of death and occupations***

Query: [fair-paper-project/Share-of-death-certificates v12](../../queries/fair-paper-project/Share-of-death-certificates/v12.rq)

```sparql
prefix xsd: <http://www.w3.org/2001/XMLSchema#>
prefix schema: <http://schema.org/>
prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>
prefix iisgv: <https://iisg.amsterdam/openarchdeaths1910_1920/vocab/>
prefix iisgv2: <https://iisg.amsterdam/openarchdeath/vocab/>
prefix gg: <http://www.gemeentegeschiedenis.nl/gg-schema#>
prefix geo: <http://www.opengis.net/ont/geosparql#>
prefix bio: <http://purl.org/vocab/bio/0.1/>

select ?year ?n_deceased ?percent_coded_placenames ?percent_coded_occupations  where {
  {
    select  ?year_n ?n_deceased_n ((xsd:float(?n_amco)/(xsd:float(?n_deceased_n))*100) as ?percent_coded_placenames_n)  ((xsd:float(?n_hisco)/(xsd:float(?n_occ))*100) as ?percent_coded_occupations_n)
    where {
      select
        ?year_n (count(?deceased) as ?n_deceased_n)(count(?amco) as ?n_amco) (count(?hisco) as ?n_hisco) (count(?occ) as ?n_occ)
      where {
        ?death a bio:Death .
        ?death bio:date ?date .
        ?death iisgv:deceased ?deceased .

        optional{
          ?death iisgv:event_location ?gemeente .
          ?gemeente gg:amsterdamCode ?amco
        }
        optional{
          ?deceased schema:hasOccupation ?occ
        }
        optional {
          ?deceased schema:hasOccupation/schema:categoryCode ?hisco
        }
        bind(year(xsd:dateTime(?date)) as ?year_n)
        filter(?year_n != 1 && ?year_n != 1940)
      }
      group by ?year_n
    }
  }
  bind(round(?percent_coded_placenames_n) as ?percent_coded_placenames_1)
  bind(str(?percent_coded_placenames_1) as ?percent_coded_placenames)
  bind(round(?percent_coded_occupations_n) as ?percent_coded_occupations_1)
  bind(str(?percent_coded_occupations_1) as ?percent_coded_occupations)
  bind(str(?n_deceased_n) as ?n_deceased)
  bind(str(?year_n) as ?year)
}
order by asc (?year)
```

*Sources*:

Gerrit Bloothooft & Kees Mandemakers, [The Zeeland Challenge](https://www.gerritbloothooft.nl/Publications/The%20Zeeland%20Challenge%20v2-2.pdf), document for benchmark, presented at workshop Data Linkage: Techniques, Challenges and Applications at Isaac Newton Institute for Mathematics, Cambridge, UK, 15 September 2016;

Van Leeuwen, M. H. D. , Maas, I. & Miles, A. (2003). *HISCO: Historical International Standard Classification of Occupations. Leuven: Leuven University Press; Zijdeman, R., & Lambert, P. (2010). Measuring social structure in the past: A comparison of historical class schemes and occupational stratification scales on Dutch 19th and early 20th century data.* Journal of Belgian History/Belgisch Tijdschrift voor Nieuwste Geschiedenis/Revue Belge de Histoire Contemporaine, 40(1-2), 111-141.

Because archives generally decide for themselves which variables from the civil registry they will index, occupations of the deceased are not available for all regions. Archives from the provinces of Drenthe, Gelderland, and Zeeland are, regrettably, the only ones to have structurally indexed all occupations of the deceased for this period.

## Share of known occupations of the deceased, aged eighteen and over, by municipality:

***Share of known occupations of the deceased, aged eighteen and over, by municipality***

Query: [fair-paper-project/Share-of-known-occupations v5](../../queries/fair-paper-project/Share-of-known-occupations/v5.rq)

```sparql
prefix xsd: <http://www.w3.org/2001/XMLSchema#>
prefix schema: <http://schema.org/>
prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>
prefix iisgv: <https://iisg.amsterdam/openarchdeaths1910_1920/vocab/>
prefix iisgv2: <https://iisg.amsterdam/openarchdeath/vocab/>
prefix gg: <http://www.gemeentegeschiedenis.nl/gg-schema#>
prefix geo: <http://www.opengis.net/ont/geosparql#>
prefix bio: <http://purl.org/vocab/bio/0.1/>
prefix bif: <http://www.openlinksw.com/schemas/bif#>
select  distinct ?amco ?gg_gemeente ?occ_n ?deceased_n ?occshare ?wktColor ?wkt ?wktTooltip
where {

  {
    select ?amco ?wkt ?gg_gemeente

      (count(?occ) as ?occ_n)
      (count(?deceased) as ?deceased_n)
    {
      {
        select (max(?wktyear) as ?max) ?gg_gemeente
        {
          ?gg_gemeente geo:hasGeometry ?geo .
          ?geo gg:year ?wktyear .
          filter(?wktyear <= "1918"^^xsd:gYear)
        } group by ?gg_gemeente
      }
      ?gg_gemeente geo:hasGeometry [gg:year ?max ;
        geo:asWKT ?wkt ] .
      ?death a bio:Death .
      ?death iisgv:deceased ?deceased .
      optional{
        ?deceased schema:hasOccupation ?occ
      }.
      ?deceased iisgv:ageYears ?age .
      # used to exclude children
      ?death bio:date ?date .
      ?death iisgv:event_location ?gemeente .
      ?gemeente gg:amsterdamCode ?amco .
      ?amco   ^gg:amsterdamCode ?gg_gemeente .
      bind(year(?date) as ?year)
      filter(?age >= "18"^^<http://www.w3.org/2001/XMLSchema#int>)

      # FILTER(!REGEX(?occ, "zonder", "i"))
      # FILTER(!REGEX(?occ, "geen"))
      # FILTER(!REGEX(?occ, "-"))
      filter  not exists {
        ?gg_gemeente gg:startDate ?startdate
        filter(?startdate >= "1918-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
      }
      filter  not exists {
        ?gg_gemeente gg:endDate ?enddate
        filter(?enddate <= "1918-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
      }
    } GROUP BY ?amco ?gg_gemeente ?wkt #added line 2025-01-21 (to be more correct speedy)
  }
  bind(xsd:float(?occ_n)/xsd:float(?deceased_n) * 100 as ?occshare)
  bind(concat('reds,', (?occshare/ 100)) as ?wktColor)
  bind(concat(substr(str(?occshare), 0, 4),'%_', strafter(str(?gg_gemeente), 'gemeentenaam/')) as ?wktTooltip)
}
order by asc (?amco)
```

# II. When and where did the epidemic hit?

The table above demonstrated that the flu did most of its damage in 1918, with many more deaths than surrounding years. As with most flu epidemics, seasonality played a role as well. Deaths surged in the fall in particular, with November 1918 being the most deadly month. But also in January through March 1919 many people seem to have succumbed to the flu when compared to a more ordinary year such as 1910.

## Total deaths in The Netherlands by month:

Query: [fair-paper-project/Total-deaths-in-The-Netherlands-by-month v4](../../queries/fair-paper-project/Total-deaths-in-The-Netherlands-by-month/v4.rq)

```sparql
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX schema: <http://schema.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX iisgv: <https://iisg.amsterdam/openarchdeaths1910_1920/vocab/>
PREFIX iisgv2: <https://iisg.amsterdam/openarchdeath/vocab/>
PREFIX gg: <http://www.gemeentegeschiedenis.nl/gg-schema#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
PREFIX bio: <http://purl.org/vocab/bio/0.1/>

SELECT ?month (sum(if(?year = "1910"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1910) 
      (sum(if(?year = "1913"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1913) 
      (sum(if(?year = "1918"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1918)
      (sum(if(?year = "1919"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1919)

WHERE {
      
  ?death a bio:Death .
  ?death iisgv:deceased ?deceased .
  ?death bio:date ?date .
 
  BIND(month(xsd:dateTime(?date)) as ?month)
  BIND(year(xsd:dateTime(?date)) as ?year)   
    
} GROUP BY ?month ORDER BY ASC(?month)
```

Linking the Amsterdam Codes in our dataset to those in [Gemeentegeschiedenis](https://www.gemeentegeschiedenis.nl/), as above, allows to map the spatial distribution of the epidemic. We compared total deaths by municipality in 1918 with the mean number of deaths during 1910-17. Excess death rates were divided into three categories: municipalities with excess death rates below the mean of 1.38 (light red); those with rates from 1.38 through 1.60 (red); and municipalities with even higher excess death rates (dark red). The map suggests hotbeds of the epidemic in Groningen, Drenthe, and Limburg, with smaller clusters in parts of North-Brabant and North-Holland. The Achterhoek, the south-west of North-Brabant and Schouwen-Duiveland seem to have been affected relatively less severe. By hovering over the map, the excess death rate and the name of the municipality will show.

## Excess mortality in 1918:

Query: [fair-paper-project/Excess-mortality-in-1918 v2](../../queries/fair-paper-project/Excess-mortality-in-1918/v2.rq)

```sparql
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX schema: <http://schema.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX iisgv: <https://iisg.amsterdam/openarchdeaths1910_1920/vocab/>
PREFIX iisgv2: <https://iisg.amsterdam/openarchdeath/vocab/>
PREFIX gg: <http://www.gemeentegeschiedenis.nl/gg-schema#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
PREFIX bio: <http://purl.org/vocab/bio/0.1/>
PREFIX bif: <http://www.openlinksw.com/schemas/bif#>

SELECT  DISTINCT ?amco  ?mean ?1918 ?excess ?wktColor ?wktTooltip  ?max ?wkt
WHERE {
  FILTER(?mean >1)   # to avoid 'division by 0' error
  FILTER(?1918 >1)
  {
    select ?amco   ?gg_gemeente  ?max ?wkt
    (sum(if(?year = "1918"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1918)
    (sum(if(?year = "1910"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1910)
    (sum(if(?year = "1911"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1911)
    (sum(if(?year = "1912"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1912) 
    (sum(if(?year = "1913"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1913)  
    (sum(if(?year = "1914"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1914) 
    (sum(if(?year = "1915"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1915)
    (sum(if(?year = "1916"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1916)
    (sum(if(?year = "1917"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1917)
    {
      {
        select (max(?wktyear) as ?max) ?gg_gemeente
        {
          ?gg_gemeente geo:hasGeometry ?geo .
          ?geo gg:year ?wktyear .
          FILTER(?wktyear <= "1918"^^xsd:gYear) 
        } GROUP BY ?gg_gemeente
      }
      ?gg_gemeente geo:hasGeometry [gg:year ?max ;
                                    geo:asWKT ?wkt ] .
      ?death a bio:Death .
      ?death iisgv:deceased ?deceased .
      ?death bio:date ?date .
      ?death iisgv:event_location ?gemeente .
      ?gemeente gg:amsterdamCode ?amco .
      ?amco   ^gg:amsterdamCode ?gg_gemeente .
      BIND(year(xsd:dateTime(?date)) as ?year)
      FILTER  NOT EXISTS {
     ?gg_gemeente gg:startDate ?startdate 
        FILTER(?startdate >= "1918-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
   }
      FILTER  NOT EXISTS {
     ?gg_gemeente gg:endDate ?enddate 
        FILTER(?enddate <= "1918-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
   }
    } GROUP BY ?amco   ?gg_gemeente  ?max ?wkt
  }
  BIND(xsd:float(?1910+?1911+?1912+?1913+?1914+?1915+?1916+?1917)/8 as ?mean) 
  BIND(xsd:decimal(?1918/?mean) as ?excess)
  BIND ( IF ( ?excess > 1.60, 1, IF ( ?excess < 1.38, 0.35, IF (?excess >= 1.38 &&  ?excess <= 1.60, 0.65, ?v ) )) AS ?category)
  BIND(concat('reds,', (?category)) as ?wktColor)
  BIND(concat(substr(STR(?excess), 0, 4),'_', STRAFTER(STR(?gg_gemeente), 'gemeentenaam/')) as ?wktTooltip)

}
ORDER BY ASC (?amco)
```

The next query zooms in on the excess mortality in November 1918, compared to the mean deaths in the same month between 1910-17. It shows that 's-Hertogenbosch, Finsterwolde, and Harderwijk experienced death rates well over fifteen times what was normal. Only nineteen of all 967 municipalities we have data for experienced below-average mortality rates, and these were mostly caused by their small size - again highlighting the severity of the epidemic. Municipalities can be browsed by entering their name in the searchbar 'Filter query results' just above the table at the left-hand side, after clicking the blue upward-facing arrow. To put the municipal rates into context: the overall excess death rate in 1918 was about 1.41.


## Excess mortality in November 1918 per municipality:

Query: [fair-paper-project/Excess-mortality-in-November-1918-per-mu v6](../../queries/fair-paper-project/Excess-mortality-in-November-1918-per-mu/v6.rq)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX schema: <http://schema.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX iisgv: <https://iisg.amsterdam/openarchdeaths1910_1920/vocab/>
PREFIX iisgv2: <https://iisg.amsterdam/openarchdeath/vocab/>
PREFIX gg: <http://www.gemeentegeschiedenis.nl/gg-schema#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
PREFIX bio: <http://purl.org/vocab/bio/0.1/>
PREFIX bif: <http://www.openlinksw.com/schemas/bif#>
SELECT   ?municipality  ?mean ?november_1918 ?excess_death_rate
WHERE {
  FILTER(?mean_ >1)   # to avoid 'division by 0' error
  FILTER(?november_1918_ >1)
  FILTER(?month = "11"^^xsd:integer)
  {
    select ?amco  ?municipality  ?month 
    (sum(if(?year = "1918"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?november_1918_)
    (sum(if(?year = "1910"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1910)
    (sum(if(?year = "1911"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1911)
    (sum(if(?year = "1912"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1912) 
    (sum(if(?year = "1913"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1913)  
    (sum(if(?year = "1914"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1914) 
    (sum(if(?year = "1915"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1915)
    (sum(if(?year = "1916"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1916)
    (sum(if(?year = "1917"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1917)
    {
      ?death a bio:Death .
      ?death iisgv:deceased ?deceased .
      ?death bio:date ?date .
      ?death iisgv:event_location ?gemeente .
      ?gemeente gg:amsterdamCode ?amco .
      ?amco gg:identifies  ?gg_gemeente .
      ?gg_gemeente gg:name ?municipality .
      FILTER  NOT EXISTS {
        ?gg_gemeente gg:startDate ?startdate 
        FILTER(?startdate >= "1920-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
      }
      FILTER  NOT EXISTS {
        ?gg_gemeente gg:endDate ?enddate 
        FILTER(?enddate <= "1920-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
      }
      BIND(year(xsd:dateTime(?date)) as ?year)
      BIND(month(xsd:dateTime(?date)) as ?month)
    } GROUP BY ?amco  ?municipality  ?month
  }   
  BIND(xsd:float(?1910+?1911+?1912+?1913+?1914+?1915+?1916+?1917)/8 as ?mean_)
  BIND(xsd:float(?november_1918_/?mean_) as ?excess_death_rate_)
  bind(str(?mean_) as ?mean) 
  bind(str(?november_1918_) as ?november_1918)
  bind(round(?excess_death_rate_) as ?excess_death_rate_1)
  bind(str(?excess_death_rate_1) as ?excess_death_rate) 
}
ORDER BY DESC (?excess_death_rate_)
```

# III. Social distribution of the flu

In contrast to many other flu outbreaks, it [has been demonstrated](https://wwwnc.cdc.gov/eid/article/12/1/05-0979-f2) that the 1918-19 epidemic was deadly for young adults in particular. We can use the age at death to examine if this holds for The Netherlands as well, and whether this was true during the wave in November 1918 and the first three months of 1919. Surprisingly, only the November 1918 wave affected young adults in - extremely - large numbers. During the next outbreak in January-March 1919 the age distribution was more in line with years without an epidemic. At the moment we can only speculate as to why. Perhaps young adults who overcame the first wave had acquired immunity by 1919, but that does not explain why the elderly, who had not been at much risk in 1918, were now affected in relatively large numbers.

Query: [fair-paper-project/Social-distribution-of-the-flu v8](../../queries/fair-paper-project/Social-distribution-of-the-flu/v8.rq)

```sparql
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX schema: <http://schema.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX iisgv: <https://iisg.amsterdam/openarchdeaths1910_1920/vocab/>
PREFIX iisgv2: <https://iisg.amsterdam/openarchdeath/vocab/>
PREFIX gg: <http://www.gemeentegeschiedenis.nl/gg-schema#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
PREFIX bio: <http://purl.org/vocab/bio/0.1/>

SELECT ?age (?1910/xsd:decimal(?total_1910)*100 as ?share_1910) (?november_1918/xsd:decimal(?november_1918_total)*100 as ?share_november_1918) 
			(?winter_1919/xsd:decimal(?winter_1919_total)*100 as ?share_winter_1919)
WHERE { 
  
   {
  
      select  ?total_1910 ?age ?november_1918_total ?winter_1919_total
    (sum(if(?year = "1918"^^<http://www.w3.org/2001/XMLSchema#int> && ?month = 11, 1, 0)) as ?november_1918) 
    (sum(if(?year = "1910"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1910) 
    (sum(if(?year = "1919"^^<http://www.w3.org/2001/XMLSchema#int> && ?month >= 3, 1, 0)) as ?winter_1919) 
    {
      
      ?death a bio:Death .
  ?death iisgv:deceased ?deceased .
 # ?deceased schema:gender "m" .
  ?deceased iisgv:ageYears ?age.
  ?death bio:date ?date .
 
  BIND(year(xsd:dateTime(?date)) as ?year)
      BIND(month(xsd:dateTime(?date)) as ?month)
  FILTER(?age > 0) # excluded because there may still be an issue with age=0
    
     { select (sum(if(?year = "1910"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?total_1910) 
      (sum(if(?year = "1918"^^<http://www.w3.org/2001/XMLSchema#int> && ?month = 11, 1, 0)) as ?november_1918_total) 
    (sum(if(?year = "1919"^^<http://www.w3.org/2001/XMLSchema#int> && ?month >= 3, 1, 0)) as ?winter_1919_total) 
      {
      
  ?death a bio:Death .
  ?death iisgv:deceased ?deceased .
  #?deceased schema:gender "m" .
  ?deceased iisgv:ageYears ?age.
  ?death bio:date ?date .
 
  BIND(year(xsd:dateTime(?date)) as ?year)
          BIND(month(xsd:dateTime(?date)) as ?month)
  FILTER(?age > 0) # excluded because there may still be a slight issue with age=0
 
       
      }}

} GROUP BY ?total_1910 ?age ?november_1918_total ?winter_1919_total
  }} ORDER BY ASC (?age)
```

Last, we examine whether people from certain occupations experienced higher death rates than usual. This could suggest they had a higher exposure to the virus. To do so, occupational titles of the deceased are grouped under occupational categories, using the HISCO Unit Group code. Only those of age of 18-45 are examined, to see if their high death rates can be (partially) explained by their occupation. Deaths per occupational group in 1918 are again compared to their corresponding mean during 1910-17. The excess death rate of this age group in general was a staggering 2.95, so people from occupational groups above this figure were even worse off. Next to nurses, who had by nature high exposure to the virus, it shows that clerks, miners, weavers, and fishermen died relatively more often in 1918. Perhaps working in closed-off environments, or with many people in the same place, provides an explanation. Those working mostly outside, such as street vendors, dockers, and bricklayers, were better off. Yet, some other groups working inside, such as tailors and shoemakers, were also affected relatively modestly, suggesting that working environments alone may not provide a sufficient explanation. In any case, and in line with [other studies](https://academic.oup.com/aje/article/187/12/2568/5060513?login=false#126180950), we observe no discernible hierarchical relation between social class - measured by HISCAM - and excess mortality.

## Excess mortality of those aged 18-45 per occupational group in 1918:

***Excess mortality of those aged 18-45 per occupational group in 1918:***

Query: [fair-paper-project/Excess-mortality-of-those-aged-18-45-per v4](../../queries/fair-paper-project/Excess-mortality-of-those-aged-18-45-per/v4.rq)

```sparql
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX schema: <http://schema.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX iisgv: <https://iisg.amsterdam/openarchdeaths1910_1920/vocab/>
PREFIX iisgv2: <https://iisg.amsterdam/openarchdeath/vocab/>
PREFIX gg: <http://www.gemeentegeschiedenis.nl/gg-schema#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
PREFIX bio: <http://purl.org/vocab/bio/0.1/>
PREFIX bif: <http://www.openlinksw.com/schemas/bif#>
SELECT  ?group_code ?occupational_group ?mean ?1918 ?excess_death_rate 
WHERE {
  FILTER(?mean_ >5)   # to avoid 'division by 0' error
  FILTER(?1918_ >0)
  {
    select ?unit_group ?occupational_group  
    (sum(if(?year = "1918"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1918_)
    (sum(if(?year = "1910"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1910)
    (sum(if(?year = "1911"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1911)
    (sum(if(?year = "1912"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1912) 
    (sum(if(?year = "1913"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1913)  
    (sum(if(?year = "1914"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1914) 
    (sum(if(?year = "1915"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1915)
    (sum(if(?year = "1916"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1916)
    (sum(if(?year = "1917"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1917)
    {
      ?death a bio:Death .
      ?death iisgv:deceased ?deceased .
      ?deceased iisgv:ageYears ?age .
      ?deceased schema:hasOccupation ?occ.
      ?occ schema:categoryCode ?hisco .
      ?hisco rdfs:subClassOf ?unit_group .
      ?unit_group schema:name ?occupational_group .
      ?death bio:date ?date .
      BIND(year(xsd:date(?date)) as ?year)
      FILTER(?age >= 18 && ?age <= 45)
    } GROUP BY ?unit_group ?occupational_group
  }   
  BIND(xsd:float(?1910+?1911+?1912+?1913+?1914+?1915+?1916+?1917)/8 as ?mean_)
  BIND(xsd:decimal(?1918_/?mean_) as ?excess_death_rate_)
  BIND(STR(STRAFTER(STR(?unit_group), 'https://iisg.amsterdam/hisco/code/hisco/')) as ?group_code)
  bind(str(?mean_) as ?mean)
  bind(str(?1918_)as ?1918)
  bind(round(?excess_death_rate_) as ?excess_death_rate_1)
  bind(str(?excess_death_rate_1) as ?excess_death_rate)
}
ORDER BY DESC (?excess_death_rate)
```

## Correlation between mean excess mortality (ages 18-45) and social class :

***Correlation between mean excess mortality (ages 18-45) and social class***

Query: [fair-paper-project/Correlation-between-mean-excess-mortalit v4](../../queries/fair-paper-project/Correlation-between-mean-excess-mortalit/v4.rq)

```sparql
prefix xsd: <http://www.w3.org/2001/XMLSchema#>
prefix schema: <http://schema.org/>
prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>
prefix iisgv: <https://iisg.amsterdam/openarchdeaths1910_1920/vocab/>
prefix iisgv2: <https://iisg.amsterdam/openarchdeath/vocab/>
prefix gg: <http://www.gemeentegeschiedenis.nl/gg-schema#>
prefix geo: <http://www.opengis.net/ont/geosparql#>
prefix bio: <http://purl.org/vocab/bio/0.1/>
prefix bif: <http://www.openlinksw.com/schemas/bif#>

select  ?hiscam ?excess_death_rate
where {
  filter(?mean >2)   # to avoid 'division by 0' error
  filter(?1918 >0)
  {
    select ?hiscam
      (sum(if(?year = "1918"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1918)
      (sum(if(?year = "1910"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1910)
      (sum(if(?year = "1911"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1911)
      (sum(if(?year = "1912"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1912)
      (sum(if(?year = "1913"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1913)
      (sum(if(?year = "1914"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1914)
      (sum(if(?year = "1915"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1915)
      (sum(if(?year = "1916"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1916)
      (sum(if(?year = "1917"^^<http://www.w3.org/2001/XMLSchema#int>, 1, 0)) as ?1917)
    {
      ?death a bio:Death .
      ?death iisgv:deceased ?deceased .
      ?deceased iisgv:ageYears ?age .
      ?deceased schema:hasOccupation ?occ.
      ?occ iisgv2:hiscam_nl ?hiscam .
      ?death bio:date ?date .

      bind(year(xsd:dateTime(?date)) as ?year)
      filter(?age >= 18 && ?age <= 45)
      filter(?hiscam > 0)
    } group by ?hiscam
  }
  bind(xsd:float(?1910+?1911+?1912+?1913+?1914+?1915+?1916+?1917)/8 as ?mean)
  bind(xsd:decimal(?1918/?mean) as ?excess_death_rate)
}
order by desc (?excess)
```

# Conclusion

By using Linked Data to connect Dutch death certificates to other datasets, such as Gemeentegeschiedenis and HISCO, we can for the first time attempt an encompassing study into the 1918-19 epidemic. Our, still preliminary, results suggest that the odds of meeting someone who carried the virus probably mattered most, and that this was partially affected by working environments, such as the number of co-workers and working inside, and also by where you lived in The Netherlands. Some regions, such as Groningen, were notably more affected than others. The next step would be to study these variables in combination, and set up a case-control study comparing the social-demographic structure of such regions with regions or municipalities that were affected to a smaller degree. In the near future, we will also be able to link these death certificates across the complete civil registry, allowing to reconstruct family trees. In this way, it will be possible to take into account household composition and genetic traits as well, such as a comparison of mortality between siblings or between different generations of the same family.

## Colophon

This datastory was created by the [CLARIAH project (WP4)](http://www.datalegend.net/).

For questions and suggestions, please email [data@iisg.nl](mailto:data@iisg.nl)

This version: October 9, 2020

This is a FAIR Paper whose URL:
- without an academic styling is https://druid.datalegend.net/fair-paper-project/-/stories/The-Spanish-Flu-Epidemic-in-NL
- with application of the academic style (currently based on the [LNCS](https://www.springer.com/gp/computer-science/lncs) requirements) is https://druid.datalegend.net/fair-paper-project/-/stories/The-Spanish-Flu-Epidemic-in-NL?lncs
