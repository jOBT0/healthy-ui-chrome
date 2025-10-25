# Client
### this is the project folder for anything related to the client of the application
CURRENTLY: we have a placeholder folder in the root of the application called 'extension'
IDEALLY: we have one react app that powers both the extension and the user portal (i.e. all functinality in this one folder) 
however this might be too complicated to coordinate between both teams given that the extension and the portal will be run and built slihgtly differently 

and the complication might undermine any gains from being DRY 
therefore it is a possibility to split the react app in two 
ideally though, extension is just a separate folder with a dedicated 'build' command 



OVERVIEW: 
this is the client, by which we mean the browser extension and any other ui that the user directly interacts with
this part of the project is written in react JS  

General components of this part of the stack 
ReactJS w/ react router DOM 
Typescript 
React Query (tanstack)  w/ axios 
Material UI 




### getting started 

dependencies 
NVM 
we use nvm to manage node versions
please install nvm from https://github.com/nvm-sh/nvm

nvm is not necessary but useful for manaing multiple node versions on your machine, and to make sure all developers are using the same node version for this project 

$ nvm install 
$ nvm use

install yarn globally if you don't have it yet
$ npm install --global yarn

install yarn dependencies
$ yarn 

run the client in dev mode
$ yarn start    

this will start a dev server at http://localhost:5173/

this project is based around the material UI library
https://mui.com/
please refer to their documentation for any UI component needs          

we are using react query, which wraps axios for our api calls in order to manage 'local' server state (i.e. to keep api calls in hooks) 

NOTES: 
- the extension build workflow is not yet integrated from the research modules
- running this app will start a generic react app with browser router already configured


