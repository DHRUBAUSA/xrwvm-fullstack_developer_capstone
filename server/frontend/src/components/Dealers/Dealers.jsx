
import React, { useState, useEffect } from 'react';
import "./Dealers.css";
import "../assets/style.css";
import Header from '../Header/Header';
import review_icon from "../assets/reviewicon.png";

const Dealers = () => {
  const [dealersList, setDealersList] = useState([]);
  const [states, setStates] = useState([]);

  const dealer_url = "/djangoapp/get_dealers";
  const dealer_url_by_state = "/djangoapp/get_dealers/";

  const filterDealers = async (state) => {
    try {
      const url = state === "All"
        ? dealer_url
        : dealer_url_by_state + encodeURIComponent(state);

      const res = await fetch(url);
      const retobj = await res.json();

      if (res.ok && Array.isArray(retobj.dealerships)) {
        setDealersList(retobj.dealerships);
      }
    } catch (error) {
      console.error("Error filtering dealerships:", error);
    }
  };

  useEffect(() => {
    const get_dealers = async () => {
      try {
        const res = await fetch(dealer_url);
        const retobj = await res.json();

        if (res.ok && Array.isArray(retobj.dealerships)) {
          const all_dealers = retobj.dealerships;
          const stateList = all_dealers.map(dealer => dealer.state);

          setStates([...new Set(stateList)]);
          setDealersList(all_dealers);
        }
      } catch (error) {
        console.error("Error fetching dealerships:", error);
      }
    };

    get_dealers();
  }, []);

  const isLoggedIn = sessionStorage.getItem("username") !== null;

  return (
    <div>
      <Header />

      <table className="table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Dealer Name</th>
            <th>City</th>
            <th>Address</th>
            <th>Zip</th>
            <th>
              <select
                name="state"
                id="state"
                defaultValue=""
                onChange={(e) => filterDealers(e.target.value)}
              >
                <option value="" disabled>State</option>
                <option value="All">All States</option>
                {states.map((state, index) => (
                  <option value={state} key={index}>{state}</option>
                ))}
              </select>
            </th>
            {isLoggedIn && <th>Review Dealer</th>}
          </tr>
        </thead>

        <tbody>
          {dealersList.map((dealer) => (
            <tr key={dealer.id}>
              <td>{dealer.id}</td>
              <td>
                <a href={`/dealer/${dealer.id}`}>
                  {dealer.full_name}
                </a>
              </td>
              <td>{dealer.city}</td>
              <td>{dealer.address}</td>
              <td>{dealer.zip}</td>
              <td>{dealer.state}</td>
              {isLoggedIn && (
                <td>
                  <a href={`/postreview/${dealer.id}`}>
                    <img
                      src={review_icon}
                      className="review_icon"
                      alt="Post Review"
                    />
                  </a>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default Dealers;
