import './AboutPage.css';

const AboutPage = () => {
  return (
    <div className="about-page">
      <h1>About SugandhSetu</h1>

      <section className="about-section">
        <h2>Our Mission</h2>
        <p>
          SugandhSetu is dedicated to transforming agricultural waste management through innovative
          technology and community engagement. We empower farmers and communities to convert citrus
          and fruit waste into valuable products while earning rewards for their contributions.
        </p>
      </section>

      <section className="about-section">
        <h2>Our Vision</h2>
        <p>
          To create a sustainable ecosystem where agricultural waste becomes a resource, contributing
          to environmental conservation and economic prosperity for farming communities across India.
        </p>
      </section>

      <section className="about-section">
        <h2>Our Objectives</h2>
        <ul>
          <li>Reduce agricultural waste through efficient collection and processing</li>
          <li>Provide economic incentives to farmers through our points and rewards system</li>
          <li>Promote sustainable practices in waste management</li>
          <li>Create value-added products from agricultural waste</li>
          <li>Build a community of environmentally conscious stakeholders</li>
        </ul>
      </section>

      <section className="about-section">
        <h2>Contact Us</h2>
        <div className="contact-info">
          <p><strong>Email:</strong> info@sugandhsetu.org</p>
          <p><strong>Phone:</strong> +91 1234567890</p>
          <p><strong>Address:</strong> Agricultural Innovation Center, India</p>
        </div>
      </section>

      <section className="about-section">
        <h2>Our Partners</h2>
        <div className="partners-grid">
          <div className="partner-card">
            <h3>Agricultural Universities</h3>
            <p>Collaborating on research and development</p>
          </div>
          <div className="partner-card">
            <h3>Government Agencies</h3>
            <p>Supporting policy and infrastructure development</p>
          </div>
          <div className="partner-card">
            <h3>Local Communities</h3>
            <p>Engaging farmers and collection centers</p>
          </div>
          <div className="partner-card">
            <h3>Industry Partners</h3>
            <p>Processing and product development</p>
          </div>
        </div>
      </section>
    </div>
  );
};

export default AboutPage;
