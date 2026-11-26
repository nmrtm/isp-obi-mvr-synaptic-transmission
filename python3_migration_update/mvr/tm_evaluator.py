#added code for bluepyopt compatibility - refer to GitHub link
#replaced xrange with range for version compatibility

# Legacy module, originally MVR_CODE/tmevaluator.py (imports updated for the mvr/ package).
import numpy as np
import bluepyopt as bpop
from mvr import tm_recursive as tmodesolve2


class TsodyksMarkramEvaluator(bpop.evaluators.Evaluator):
    def __init__(self, data, params):
        """
        
        """

        super(TsodyksMarkramEvaluator, self).__init__()
        self.t_stims = data[0]#{freq:vals["t_spikes"] for freq, vals in data.items()}
        self.amplitudes = data[1]#{freq:vals["amps"] for freq, vals in data.items()}
        self.params = params
        self.params = [bpop.parameters.Parameter(name, bounds=(minval, maxval))
                       for name, minval, maxval in self.params]

        # Bpop Objectives
        self.objectives = ([bpop.objectives.Objective("amplitude_%i"%(i))
                                for i in range(len(self.t_stims))])
    
    def generate_model(self, individual):
        """Calls numerical solver `tmodesolve.py` and returns amplitudes based on the input parameters"""
        amps = tmodesolve2.spike_amplitudes(*individual)
        return amps

    def evaluate_with_lists(self, individual):
        #print('IND',*individual)
        """Errors used by BluePyOpt for the optimization"""  
        #print(individual)
        candidate_amps = self.generate_model(individual)
        error = (np.power(self.amplitudes - candidate_amps, 2))
        return error

    #added bluepyopt compatibility - refer to GitHub
    def init_simulator_and_evaluate_with_lists(self, individual):
        return self.evaluate_with_lists(individual)
    
