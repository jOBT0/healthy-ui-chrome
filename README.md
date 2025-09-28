# Healthy UI Chrome

A chrome extension that explores ways of modifying a user's YouTube experience encouraging a healthy social media experience. The goal is to create a free open source project for the public that is maintained and expanded upon by the community.

The development team is divided into two groups:
- The Software Engineering group
- The Research Objects group

The Software Engineering group is in charge of the application's main user interface and the backend databases. This group creates the views where data from the research objects will be displayed. This groups also provides all the API signatures for the research group developers to use.

The Research Object group are the research developers who are responsible for a single feature. They never interact with the GIU but instead use the APIs provided to them. These developers are the experts of the feature they are researching and building.

Please see the [project wiki pages](https://gitlab.cs.mcgill.ca/jvybihal/healthu-ui-chrome/-/wikis/home) for living project documentation.  

###  Note
This repository is currently in a transitional phase as we establish a final architecture 
Currently it's best described as a collection of individually authored, unintegrated project modules  
Please look inside a given sub-project folder README for context


### Overview

The project is composed of three root modules: (a) the frontend GUI user facing interface, (b) the middleware providing the functionality of the extension, and (c) the backend, both server and local storage, that provides the control and content data.

## Getting Started

https://gitlab.cs.mcgill.ca/jvybihal/healthu-ui-chrome/-/wikis/Technical/Getting-Started

## CI/CD and git flow 

We follow a simplified [git flow](https://www.atlassian.com/git/tutorials/comparing-workflows/gitflow-workflow) 
we have two protected branches 
*main*  
*staging*
and additionally *develop*

please do not commit directly to main or staging. 
Instead create a feature branch such as 
feature/my-feature 

when your branch is ready for merging you can commit create a merge commit into develop 
then a PR should be opened to merge develop into staging.  



## Architecture

https://gitlab.cs.mcgill.ca/jvybihal/healthu-ui-chrome/-/wikis/Technical/High-Level-Architecture


### Frontend

An overview of the frontend can be found above in the [architecture overview wiki page](https://gitlab.cs.mcgill.ca/jvybihal/healthu-ui-chrome/-/wikis/Technical/High-Level-Architecture)
However detailed documentation is still @todo

### Backend
An overview of the frontend can be found above in the [architecture overview wiki page](https://gitlab.cs.mcgill.ca/jvybihal/healthu-ui-chrome/-/wikis/Technical/High-Level-Architecture)
However detailed documentation is still @todo

### Research Objects

TBD



## Projects To Work On

This section defines the most immediate work and is divided into: (a) bug fixes, (b) integration, and (c) new features.
A draft of potential modules is [here](https://gitlab.cs.mcgill.ca/jvybihal/healthu-ui-chrome/-/wikis/Module-Roadmap) 


### Issue Queue

https://gitlab.cs.mcgill.ca/jvybihal/healthu-ui-chrome/-/issues


### Next steps (new features)

- Designing the new GUI and defining the research object API signatures

- TBD


