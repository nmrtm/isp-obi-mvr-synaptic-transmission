#experimental is now now passed as an arg instead of a global variable,
# and DEAP classes/toolbox are created only when needed.
# it  needs to be cleaned up, but it works

# Legacy module, originally MVR_CODE/UDF_GeneticAlgorithm.py.

from deap import base, creator, tools
import random
from mvr import trace_analysis as at


def params(low,up):
    return [random.uniform(a,b) for a,b in zip(low,up)]


IND_SIZE = 3 # --> check, U, D and F
#IND_SIZE = 2

#Definition of parametres intervals for creating the random U, D, F sets
## Lowest values
LOW_INIT = [0.01, 0.01, 0.01] #np.zeros(IND_SIZE)

## Highest values for U = 1.0, F = 1000.0 amd D = 2000.0
UP_INIT = [1.0, 10000.0, 10000.0]

### NGEN = number of generations, CXPB = couple conection parametre? and MTPB = mutation parametre?
CXPB,MTPB,NGEN = 0.5,0.3,500


# # We will create a new set of 500 UDFs. From them we will compute the possible maximum of the trace that this create
# # and after we will compare them with the real peaks that we have in the real mean-trace
# toolbox = base.Toolbox()
# toolbox.register('attribute',params,LOW_INIT,UP_INIT)
# toolbox.register('individual',tools.initIterate,creator.Individual,toolbox.attribute)
# toolbox.register('population',tools.initRepeat,list,toolbox.individual)

def evaluate(test, experimental):
    fitness_val, sim_peaks = at.compute_fitness(test[0], test[1],test[2], experimental) #u_se,fac,dep, trace_peaks 
    return fitness_val


# Some limit values for the mutation are also needed.
## lowest values
LOW_MUTATE = [0.01, 0.01, 0.01] #list(np.zeros(IND_SIZE))

## highest values for U, F and D
UP_MUTATE = [1.0,10000.0,10000.0]

# toolbox.register('mate',tools.cxTwoPoint)
# toolbox.register('mutate',tools.mutPolynomialBounded,eta=0.5,low=LOW_MUTATE,up=UP_MUTATE,indpb=0.1)
# toolbox.register('select',tools.selTournament,tournsize=3)
# toolbox.register('evaluate',evaluate)

def build_toolbox(experimental):
    """
    Build the DEAP classes and toolbox only when a fit is requested.
    it allows repeated calls from a notebook without DEAP class overwrite warnings
    """

    if not hasattr(creator, "MVRFitnessMin"):
        creator.create("MVRFitnessMin",base.Fitness,weights=(-1.0,))

    if not hasattr(creator, "MVRIndividual"):
        creator.create("MVRIndividual",list,fitness=creator.MVRFitnessMin)

    toolbox = base.Toolbox()

    toolbox.register("attribute",params,LOW_INIT,UP_INIT)
    toolbox.register("individual",tools.initIterate,creator.MVRIndividual, toolbox.attribute)
    toolbox.register("population",tools.initRepeat,list,toolbox.individual)

#same as legacy
    toolbox.register('mate',tools.cxTwoPoint)
    toolbox.register('mutate',tools.mutPolynomialBounded,eta=0.5,low=LOW_MUTATE,up=UP_MUTATE,indpb=0.1)
    toolbox.register('select',tools.selTournament,tournsize=3)
    toolbox.register('evaluate',evaluate,experimental=experimental)

    return toolbox


def main_ga(experimental):
    """
    Fit U, F and D to the supplied experimental peak values.
    """
    if len(experimental) == 0:
        return [0.,0.,0.,0.,0.,0.,0.]

    toolbox = build_toolbox(experimental) #added

    pop = toolbox.population(n=2000)

    #print(pop)
    fitnesses = list(map(toolbox.evaluate,pop))
    #print('fitnesses,', fitnesses)
    #fitnesses = []
    #for p in pop:
       #    f = evaluate(p)
       #    fitnesses.append(f)

   # start fitting with genetic algorithm
    for ind,fit in zip(pop,fitnesses):
        #print('ind',ind)
        #print('fit',fit)
        ind.fitness.values = (fit,) #assign the fitness to the individuals of a population
          
    for g in range(NGEN):
        offspring = toolbox.select(pop,len(pop)) #select the best inds
        offspring = list(map(toolbox.clone,offspring))###########################
        #offspring = []
        #for o in offspring:
#            offclone = toolbox.clone(o)
 #           offspring.append(offclone)
       
        #print 'offspring=%s' % offspring
        for child1,child2 in zip(offspring[::2],offspring[1::2]): #mating is random #child1=starting from 0 select every two    steps// child2=starting from 1.....
            if random.random() < CXPB:
                toolbox.mate(child1,child2)
                del child1.fitness.values
                del child2.fitness.values

        for mutant in offspring:
            if random.random() < MTPB:
                toolbox.mutate(mutant)
                del mutant.fitness.values

        # Now we have a set of ind = (U, D, F) some of them have a non valid fit_value
        invalid_ind = [ind for ind in offspring if not ind.fitness.valid]
        fitnesses = list(map(toolbox.evaluate, invalid_ind))########################
        #fitnesses = []
        #for inval in invalid_ind:
        #    ivi = evaluate(inval)
        #    fitnesses.append(ivi)
        #print('fitnesses2,', fitnesses)
              
        for ind, fit in zip(invalid_ind, fitnesses):  # Try to fit the values with bad fitting again
            ind.fitness.values = (fit,)
        pop[:] = offspring
        #print('pop, ',pop)

        if g%50 == 0:
            print ('Generation: {0}'.format(g))
   #######################         
    fitness_vals = []

    for j in pop:
        fitness_vals.append(j.fitness.values)
        minfit = min(fitness_vals)

    for best_fit in range(len(pop)):
        if pop[best_fit].fitness.values[0] == minfit[0]:
            club = list(pop[best_fit])
            club.append(minfit[0])

    return club



# 1) population fitness is evaluated;
# 2) create a reflist of most fit individuals;
# 3) go through each ind and mate with probability px. if mate, delete previous ind; 4)

