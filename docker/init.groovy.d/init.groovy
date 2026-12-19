import jenkins.model.*
import hudson.slaves.*
import hudson.model.*
import hudson.triggers.SCMTrigger
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition
import hudson.plugins.git.*

def instance = Jenkins.getInstanceOrNull()
if (instance == null) {
    return
}

// Controller should not execute builds itself
instance.setNumExecutors(0)

// Fixed inbound agent TCP port
instance.setSlaveAgentPort(50000)

def nodeName = "fa23-bse-048-linux"

if (instance.getNode(nodeName) == null) {
    def launcher = new JNLPLauncher(true)
    def node = new DumbSlave(nodeName, "/home/jenkins/agent", launcher)
    node.setLabelString(nodeName)
    node.setNumExecutors(1)
    node.setMode(Node.Mode.EXCLUSIVE)
    node.setRetentionStrategy(new RetentionStrategy.Always())
    instance.addNode(node)
    instance.save()
}

// Export the agent secret so the agent container can connect
try {
    def node = instance.getNode(nodeName)
    def secret = node.getComputer().getJnlpMac()
    new File("/var/jenkins_home/agent-secret.txt").text = secret
} catch (Exception e) {
    new File("/var/jenkins_home/agent-secret.txt").text = "ERROR: " + e.toString()
}

// Pipeline job: Pipeline script from SCM with SCM polling every 2 minutes
def jobName = "fa23-bse-048-assignment-pipeline"

if (instance.getItem(jobName) == null) {
    def job = instance.createProject(WorkflowJob, jobName)
    def scm = new GitSCM(
        [new UserRemoteConfig("https://github.com/MesumAbbas1212/DevOps-Assignment-03.git", null, null, "origin")],
        [new BranchSpec("*/main")],
        false, [], null, null, [])
    def defn = new CpsScmFlowDefinition(scm, "Jenkinsfile")
    defn.setLightweight(true)
    job.setDefinition(defn)
    job.setDescription("CSC418 Assignment 3 - Jenkins Pipeline - FA23-BSE-048")
    job.addTrigger(new SCMTrigger("H/2 * * * *"))
    job.save()
}
